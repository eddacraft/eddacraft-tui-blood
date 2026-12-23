# Optional command runner

Use [the probe](../examples/runner_probe/main.blood) as a small executable
example. Register first-level commands in order. With no command name the
runner selects the first one. An empty registry has no default.

For a small program, return `runner.launch_cli(run)` from a `main` returning
`u8` with `std.sys.Env` and `std.sys.Stdio`. It reads UTF-8 process arguments,
checks stdout with `is_tty(1)`, dispatches and writes the result. The
[example manifest](../examples/runner_probe/package.blood) grants the
executable these capabilities.

The global parser recognizes `-h`, `--help`, `-V`, `--version`, `--no-tui`,
`--theme NAME` and `--config PATH`. Theme and config also accept `=VALUE`.
Use `--` to end global parsing. In this invocation

```sh
tool --theme ember --config './my cfg/tool.toml' doctor --help -- '' 'two words'
```

the handler gets `doctor` and four unchanged arguments. It owns command
syntax, theme lookup and loading the file at the supplied path. Help and
version before the command return immediately. Invalid globals or command
selection return a typed `RunnerError` without running the handler.

## Bring your own parser

Build `eddatui.RunnerOptions` and pass them by move to
`runner.launch_with(move options, is_tty, run)`. For explicit argument
vectors without the program name, use
`runner.launch_with_args(args, is_tty, run)`. Both return a
`RunnerResult` for inspection. Use `result.write()` to publish it and get
the exit code. An `.Exit` writes the handler's exact stdout and preserves
its status, including nonzero codes. An `.Error` writes a diagnostic to
stderr and returns 1. A stream write failure also returns 1.

Both paths pass a populated command and the effective mode to the handler.
Redirected stdout and explicit plain mode always select `.Plain`. Keep
plain output free of terminal controls. Only the `.Tui` branch of a
handler should call [open_session](session.md). Use an inline callback
such as `runner.launch_cli() { options => run(options) }` to use the host
services provided by the application. Handle session fallback and close
an active host before returning.

## Evidence

Run `blood test -k runner_contract` with the [checkout tools](../README.md).
The tests count handler calls and simulated terminal entries. The
[pipe observer](../tests/runner_probe.py) runs a compiled child with a
ten-second timeout per invocation and checks status, stdout and stderr
separately. The sample covers UTF-8 input and simulated interactive
handoff on Linux x86-64. Physical terminals and non-UTF-8 paths remain
outside this check.
