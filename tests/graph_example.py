"""Exercise a built graph example entirely on private PTYs and pipes."""

import fcntl
import os
import select
import subprocess
import sys
import termios
import time
import unittest

from terminal_session import entry, teardown


BINARY = sys.argv.pop(1)
ENV = {"TERM": "xterm-256color"}


class GraphExample(unittest.TestCase):
    def test_plain(self):
        run = subprocess.run([BINARY], env=ENV, input=b"", capture_output=True,
                             timeout=5, check=True)
        self.assertEqual(run.stderr, b"")
        self.assertIn(b"| B   |   |  C  |", run.stdout)
        self.assertNotIn(b"\x1b", run.stdout)

    def interact(self, keys, selected):
        master, slave = os.openpty()
        self.addCleanup(os.close, master)
        self.addCleanup(os.close, slave)
        termios.tcsetwinsize(slave, (24, 80))

        def state():
            return termios.tcgetattr(slave), fcntl.fcntl(slave, fcntl.F_GETFL)

        before = state()
        wire = bytearray()
        with subprocess.Popen([BINARY], stdin=slave, stdout=slave, stderr=subprocess.PIPE,
                              env=ENV, process_group=0) as child:
            try:
                sent = False
                end = time.monotonic() + 5
                while time.monotonic() < end:
                    if select.select([master], [], [], 0.05)[0]:
                        wire.extend(os.read(master, 4096))
                        if not sent and b"q quit" in wire:
                            # A final Tab in the same read must not reach the graph.
                            os.write(master, keys + b"q\t")
                            sent = True
                    elif child.poll() is not None:
                        break
                self.assertTrue(sent, wire)
                self.assertEqual(child.wait(timeout=1), 0)
                self.assertEqual(child.stderr.read(), b"")
            finally:
                if child.poll() is None:
                    child.kill()
                    child.wait(timeout=1)
        self.assertTrue(wire.startswith(entry(True)))
        self.assertTrue(wire.endswith(teardown(True) + b"Selected " + selected + b"\r\n"), wire)
        for seq in (b"\x1b[?1003h", b"\x1b[?1006h", b"\x1b[?1003l", b"\x1b[?1006l"):
            self.assertEqual(wire.count(seq), 1)
        self.assertEqual(state(), before)

    def test_keyboard(self):
        self.interact(b"\t\t", b"B")

    def test_pointer(self):
        # C's label is at zero-based (16,8) in the diamond fixture.
        self.interact(b"\x1b[<0;17;9M\x1b[<0;17;9m", b"C")


if __name__ == "__main__":
    unittest.main()
