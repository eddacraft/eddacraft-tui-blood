"""Observe the Windows probe on private Linux PTYs only."""

import fcntl
import os
import select
import signal
import subprocess
import termios
import time
import unittest

from probe_build import built_probe
from terminal_session import CLOSE_LINK, entry, teardown


class Probe(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.binary = cls.enterClassContext(built_probe("windows_probe"))

    def state(self):
        return termios.tcgetattr(self.slave), fcntl.fcntl(self.slave, fcntl.F_GETFL)

    def start(self, mode):
        self.master, self.slave = os.openpty()
        self.addCleanup(os.close, self.master)
        self.addCleanup(os.close, self.slave)
        termios.tcsetwinsize(self.slave, (24, 80))
        self.saved = self.state()
        self.child = self.enterContext(subprocess.Popen(
            [self.binary], stdin=self.slave, stdout=self.slave, stderr=subprocess.PIPE,
            env={"TERM": "xterm-256color", "EDDATUI_WINDOWS_PROBE": mode},
        ))
        self.addCleanup(self.reap)

    def reap(self):
        if self.child.poll() is None:
            self.child.kill()
            self.child.wait(timeout=5)

    def finish(self, diagnostic, status=0):
        code = self.child.wait(timeout=5)
        self.assertEqual((code, self.child.stderr.read()), (status, diagnostic))
        self.assertFalse(select.select([self.master], [], [], 0)[0], "extra wire bytes")
        self.assertEqual(self.state(), self.saved)

    def expect(self, expected):
        observed = bytearray()
        end = time.monotonic() + 5
        while len(observed) < len(expected):
            left = end - time.monotonic()
            if left <= 0 or not select.select([self.master], [], [], left)[0]:
                break
            observed.extend(os.read(self.master, len(expected) - len(observed)))
        self.assertEqual(observed, expected)

    def unavailable(self, target):
        self.start(target)
        self.finish(b"unavailable\n")
        print(target, "unavailable")

    def test_x86_64(self):
        self.unavailable("windows-x86-64")

    def test_arm64(self):
        self.unavailable("windows-arm64")

    def active(self):
        self.start("console")
        self.expect(entry(False) + b"First wait. Press x.\r\n")
        self.assertFalse(self.state()[0][3] & (termios.ICANON | termios.ECHO))

    def test_console(self):
        self.active()
        self.assertEqual(os.write(self.master, b"x"), 1)
        self.wake_and_resize()

    def test_inband_reports(self):
        self.active()
        # WezTerm sends focus-in on entry. Size reports can precede or accompany x.
        os.write(self.master, b"\x1b[I")
        os.write(self.master, b"\x1b[48;24;80;480;800t\x1b[O\x1b[I")
        time.sleep(0.03)
        os.write(self.master, b"\x1b[48;24;80;480;800tx")
        self.wake_and_resize(inband=True)

    def wake_and_resize(self, inband=False):
        self.expect(b"Key received. Do not type or resize.\r\n")
        self.expect(b"Worker woke the host. Resize now.\r\n")
        termios.tcsetwinsize(self.slave, (32, 96))
        # The child has no controlling terminal to deliver SIGWINCH for us.
        if inband:
            os.write(self.master, b"\x1b[48;32;96;640;960t")
        self.child.send_signal(signal.SIGWINCH)
        self.expect(teardown(False))
        self.finish(b"opening host\nresize 96x32, closed\n")
        print("inband key wake resize restored" if inband else "console key wake resize restored")

    def test_wrong_key(self):
        self.active()
        self.assertEqual(os.write(self.master, b"y"), 1)
        self.expect(teardown(False))
        self.finish(b"opening host\nexpected x\n", 1)
        print("wrong key restored")

    def test_interrupt(self):
        self.active()
        self.child.send_signal(signal.SIGINT)
        self.expect(CLOSE_LINK + teardown(False))
        self.finish(b"opening host\n", -signal.SIGINT)
        print("interrupt restored")


if __name__ == "__main__":
    unittest.main()
