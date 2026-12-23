# Terminal sessions

Call `eddatui.open_session(mouse)` once at the edge of a terminal
application. It uses standard input and output. Use
`eddatui.open_session_fds(input, output, mouse)` to borrow an existing
pair of POSIX descriptors. Keep them open through teardown.

Match the returned `Session` by move, as in the
[probe](../examples/session_probe/main.blood).

- `.Active { host }` owns the terminal. Pass the host by mutable borrow
  to application code. Consume it exactly once with
  `terminal.Host.close(move host)` even after an I/O error. Check the
  returned status, where zero means success and a positive value is an
  errno. Attempting a second interactive entry on the same terminal
  returns `.Failed` with `EBUSY` and leaves the outer owner intact.
- `.Plain` means write ordinary text. Windows and other non-POSIX
  targets, absent or empty `TERM`, `TERM=dumb` and non-tty descriptors
  take this path before raw mode. The toolkit treats failed tty checks
  as `ENOTTY`, so callers must still check plain output errors.
- `.Failed { code }` reports the host's entry error. For example,
  a read-only tty rejects the first mode write with `EBADF`. The host
  rolls back raw mode and releases the owner before returning. Retry
  with a writable output descriptor.

The pinned toolkit owns raw settings, alternate screen, hidden cursor,
focus reports, bracketed paste and in-band resize requests. Mouse mode
adds motion and SGR mouse reports. Keyboard negotiation and capability
probes are disabled. Its exit cleanup saves the inverse of each mode
before writing that mode. There is no second application cleanup handler.

## Capabilities

Use the [probe manifest](../examples/session_probe/package.blood) to
configure an interactive executable. Both dependencies need `.Env` and
`allow_ffi: true`. Provide `terminal.HostSys`, `std.os.Libc` and
`std.os.ExitCleanup` in the executable. The empty local FFI symbol list
allows this wiring without declaring any new external symbols. The probe
uses `.Stdio` for markers and plain output. Only library tests request
`.Process` for the Python observer. Headless rendering never calls the
session entry points.

## Linux evidence

With the [checkout tools](../README.md) and Python 3.11+, run
`BLOOD_NO_VERDICT_CACHE=1 blood test -k terminal_session`. To see each
status and escaped transcript, run `python3 tests/terminal_session.py`.
The observer builds the probe in a temporary workspace and supplies
private PTYs or pipes. Each case checks final termios and file status
flags, as well as exact output.

On Linux x86-64 with native Blood 0.0.19, SIGINT terminates the child
by signal 2. SIGTSTP restores the terminal before stopping, and SIGCONT
re-enters once. A deliberate assertion trap prints the Blood diagnostic
and exits 101. These tests cover sequential nesting, a writable terminal
during cleanup and one suspend cycle. They do not establish recovery
after SIGKILL or device loss, concurrent ownership, visual emulator
behavior, other runtimes or native Windows and macOS support.
