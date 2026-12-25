"""Observe the public Blood session API on private Linux PTYs and pipes."""

import fcntl
import os
import select
import signal
import sys
import subprocess
import termios
import time
import unittest

from probe_build import built_probe


TIMEOUT = 5
CLOSE_LINK = b"\x1b]8;;\x1b\\"


def entry(mouse):
    pointer = b"\x1b[?1003h\x1b[?1006h" if mouse else b""
    return b"\x1b[?1049h\x1b[?25l\x1b[?1004h\x1b[?2004h" + pointer + b"\x1b[?2048h"


def teardown(mouse):
    pointer = b"\x1b[?1006l\x1b[?1003l" if mouse else b""
    return (b"\x1b[?2048l" + pointer + b"\x1b[?2004l\x1b[?1004l\x1b[?2026l"
            + CLOSE_LINK + b"\x1b[0m\x1b[?25h\x1b[r\x1b[?1049l")


class Terminal(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.binary = cls.enterClassContext(built_probe("session_probe"))

    def state(self):
        return (termios.tcgetattr(self.slave),
                [fcntl.fcntl(fd, fcntl.F_GETFL) for fd in self.descriptors])

    def start(self, case):
        self.case = case
        self.mouse = case in ("mouse", "reuse_mouse", "graph_reentry", "graph_interrupt")
        self.wire = bytearray()
        self.master, self.slave = os.openpty()
        self.addCleanup(os.close, self.master)
        self.addCleanup(os.close, self.slave)
        os.set_blocking(self.master, False)
        self.descriptors = [self.slave]
        output = self.slave
        if case in ("reuse", "reuse_mouse"):
            # Separate open file descriptions so either flag restoration can fail.
            output = os.open(os.ttyname(self.slave), os.O_WRONLY | os.O_NOCTTY)
            self.addCleanup(os.close, output)
            self.descriptors.append(output)
        env = {"TERM": "dumb" if case in ("dumb", "graph_plain") else "xterm-256color",
               "EDDATUI_CASE": case}
        if case == "rollback":
            ro = os.open(os.ttyname(self.slave), os.O_RDONLY | os.O_NOCTTY)
            self.addCleanup(os.close, ro)
            self.descriptors.append(ro)
            env["EDDATUI_READ_ONLY"] = str(ro)
        if sys.platform == "darwin":
            # XNU exposes FWASWRITTEN in F_GETFL after the first write.
            # Establish that history on the actual output descriptor before
            # the baseline. Keep the probe transcript separate.
            self.assertEqual(os.write(output, b"."), 1)
            self.expect(b".")
            self.wire.clear()
            self.check_empty_input()
        self.saved = self.state()
        # Same session as the parent, separate non-orphaned process group for TSTP.
        self.child = self.enterContext(subprocess.Popen(
            [self.binary], env=env, process_group=0,
            pass_fds=self.descriptors[1:] if case == "rollback" else (),
            stdin=subprocess.PIPE if case == "stdin" else self.slave,
            stdout=subprocess.PIPE if case == "stdout" else output,
            stderr=subprocess.PIPE,
        ))
        self.addCleanup(self.reap)
        if self.child.stdin:
            self.child.stdin.close()

    def check_empty_input(self):
        # Darwin marks input PENDIN when the driver re-enables ICANON.
        # FIONREAD processes it without consuming or flushing input.
        empty = bytes(4)
        self.assertEqual(fcntl.ioctl(self.slave, termios.FIONREAD, empty), empty)

    def reap(self):
        if self.child.poll() is None:
            self.child.kill()
            self.child.wait(timeout=TIMEOUT)

    def expect(self, expected, fd=None):
        observed = bytearray()
        end = time.monotonic() + TIMEOUT
        source = self.master if fd is None else fd
        while len(observed) < len(expected):
            left = end - time.monotonic()
            if left <= 0 or not select.select([source], [], [], left)[0]:
                break
            chunk = os.read(source, len(expected) - len(observed))
            if not chunk:
                break
            observed.extend(chunk)
        self.assertEqual(observed, expected)
        if fd is None:
            self.wire.extend(observed)

    def raw(self):
        attrs, _ = self.state()
        self.assertFalse(attrs[0] & (termios.IXON | termios.ICRNL))
        self.assertFalse(attrs[1] & termios.OPOST)
        self.assertFalse(attrs[3] & (termios.ICANON | termios.ECHO | termios.ISIG | termios.IEXTEN))

    def active(self):
        self.expect(entry(self.mouse) + b"active")
        self.raw()

    def key(self):
        self.assertEqual(os.write(self.master, b"x"), 1)

    def finish(self, obligation, status=0, plain=False):
        self.assertEqual(self.child.wait(timeout=TIMEOUT), status)
        errors = self.child.stderr.read()
        if self.case == "trap":
            self.assertIn(b"blood trap: assertion_failed in session_probe:session_probe.deliberate_trap", errors)
        else:
            self.assertEqual(errors, b"")
        if self.child.stdout:
            self.assertEqual(self.child.stdout.read(), b"plain")
        elif plain:
            self.expect(b"plain")
        else:
            # Emergency cleanup closes any open hyperlink before normal inverses.
            self.expect((CLOSE_LINK if status else b"") + teardown(self.mouse))
        self.assertFalse(select.select([self.master], [], [], 0)[0], "extra wire bytes")
        if sys.platform == "darwin":
            self.check_empty_input()
        self.assertEqual(self.state(), self.saved)
        print(f"{self.case} exit={status} restored=yes wire={bytes(self.wire)!r}")
        prefix = "GRAPH" if self.case.startswith("graph_") else "TERM"
        print(f"{prefix}-{obligation}@1 {self.case}")

    def owner(self, case):
        self.start(case)
        self.active()
        self.key()
        self.expect(b"outer")
        self.raw()
        self.key()
        self.finish("OWNER")

    def test_owner(self):
        self.owner("owner")

    def test_mouse(self):
        self.owner("mouse")

    def reuse(self, case):
        self.start(case)
        self.active()
        # Host.read may temporarily toggle O_NONBLOCK. finish checks both flags and termios.
        live = termios.tcgetattr(self.slave)
        self.key()
        self.expect(b"inner")
        self.assertEqual(termios.tcgetattr(self.slave), live)
        self.key()
        self.expect(b"outer")
        self.assertEqual(termios.tcgetattr(self.slave), live)
        self.key()
        self.finish("OWNER")
        print(f"PAR-SESSION@2 {case}")

    def test_reuse(self):
        self.reuse("reuse")

    def test_reuse_mouse(self):
        self.reuse("reuse_mouse")

    def test_graph_reentry(self):
        self.start("graph_reentry")
        self.active()
        self.key()
        self.expect(teardown(True))
        self.expect(b"closed\n", self.child.stderr.fileno())
        self.assertEqual(self.state(), self.saved)
        # A line for the caller between sessions, with canonical echo.
        os.write(self.master, b"y\n")
        self.expect(b"y\r\n")
        self.active()
        self.key()
        self.finish("MOUSE")

    def test_graph_interrupt(self):
        self.start("graph_interrupt")
        self.active()
        self.child.send_signal(signal.SIGINT)
        self.finish("MOUSE", -signal.SIGINT)

    def test_graph_plain(self):
        self.start("graph_plain")
        self.finish("MOUSE", plain=True)

    def test_graph_refused(self):
        self.start("graph_refused")
        self.active()
        self.key()
        self.expect(b"outer")
        self.raw()
        self.key()
        self.finish("MOUSE")

    def test_rollback(self):
        self.start("rollback")
        self.expect(b"rolled\n", self.child.stderr.fileno())
        self.assertEqual(self.state(), self.saved)
        os.write(self.master, b"\n")
        self.expect(b"\r\n")  # Canonical echo before retry.
        self.active()
        self.key()
        self.finish("ROLLBACK")

    def test_interrupt(self):
        self.start("interrupt")
        self.active()
        self.child.send_signal(signal.SIGINT)
        self.finish("INTERRUPT", -signal.SIGINT)

    def test_suspend(self):
        self.start("suspend")
        self.active()
        self.child.send_signal(signal.SIGTSTP)
        end = time.monotonic() + TIMEOUT
        while True:
            pid, status = os.waitpid(self.child.pid, os.WNOHANG | os.WUNTRACED)
            if pid:
                self.assertTrue(os.WIFSTOPPED(status))
                self.assertEqual(os.WSTOPSIG(status), signal.SIGTSTP)
                break
            self.assertLess(time.monotonic(), end, "child did not stop")
            time.sleep(0.01)
        self.expect(CLOSE_LINK + teardown(False))
        self.assertEqual(self.state(), self.saved)
        self.child.send_signal(signal.SIGCONT)
        self.expect(entry(False))
        self.raw()
        self.key()
        self.finish("SUSPEND")

    def test_trap(self):
        self.start("trap")
        self.active()
        self.key()
        self.finish("TRAP", 101)

    def test_stdin_pipe(self):
        self.start("stdin")
        self.finish("PLAIN", plain=True)

    def test_stdout_pipe(self):
        self.start("stdout")
        self.finish("PLAIN", plain=True)

    def test_dumb_terminal(self):
        self.start("dumb")
        self.finish("PLAIN", plain=True)


if __name__ == "__main__":
    unittest.main()
