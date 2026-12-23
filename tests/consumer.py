"""Exercise the public example without touching the caller's terminal."""

import os
import subprocess
import tempfile
import termios
import unittest
from pathlib import Path


class Consumer(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        directory = cls.enterClassContext(tempfile.TemporaryDirectory())
        cls.binary = Path(directory) / "label"
        subprocess.run(
            ["blood", "--frozen", "build", "label.main", "-o", cls.binary],
            check=True,
            timeout=180,
        )

    def test_redirected_label(self):
        result = subprocess.run(
            [self.binary], input=b"", capture_output=True, timeout=10
        )
        self.assertEqual((result.returncode, result.stdout, result.stderr),
                         (0, b"eddacraft\n", b""))

    def test_terminal_unchanged(self):
        master, slave = os.openpty()
        self.addCleanup(os.close, master)
        self.addCleanup(os.close, slave)
        before = termios.tcgetattr(slave)
        subprocess.run(
            [self.binary], stdin=slave, stdout=slave, stderr=slave,
            check=True, timeout=10,
        )
        self.assertEqual(termios.tcgetattr(slave), before)

        # The terminal line discipline may translate LF to CRLF.
        flags = before[1]
        crlf = flags & termios.OPOST and flags & termios.ONLCR
        os.set_blocking(master, False)
        output = bytearray()
        while True:
            try:
                chunk = os.read(master, 4096)
            except BlockingIOError:
                break
            if not chunk:
                break
            output.extend(chunk)
        self.assertEqual(output, b"eddacraft\r\n" if crlf else b"eddacraft\n")


if __name__ == "__main__":
    unittest.main()
