# OSC 7501 program status

Use `eddatui.program_status` when the application already owns terminal I/O.
Pass the user's opt-in and the actual output descriptor's tty status.
If either is false, the session forwards all input and emits no protocol
bytes. Keep writing ordinary progress text even if negotiation fails.

## Caller lifecycle

The following transcript uses a single read containing two keys and a
reply. The application owns the output string and the input byte buffer.

```blood
let .Some(job) = eddatui.osc_target(.Some("build"), .Some("run-1")) else { fail NotFound {} }
let out = ""
let keys = std.bytes.Bytes.new()
let status = eddatui.program_status(job, true, true, 100, mut out)
status.receive(42, b"q\x1b]7501;?:states=working,done\x07x", mut keys)
assert keys.to_str()? == "qx"
status.report(.Working { progress: .Some(25) }, "Build", "", mut out)
status.finish(mut keys, mut out)
```

In a live application, flush the query to the interactive output first.
Pass each raw read to `receive` before key decoding, then drain `keys` into
the existing input decoder. Use one monotonic clock for the absolute
deadline and all arrival times. Schedule an empty read via
`status.receive(deadline, b"", mut keys)` if the deadline passes without
input. The first valid reply before the deadline enables reporting.
Partial candidates are held until resolved, timed out or closed. Rejected
candidates, late replies and unrelated bytes pass through in order,
including bytes following a match in the same read.

Drain the caller's buffers regularly. On every exit path, call `finish`
before restoring the terminal, forward any held input and flush the final
output. It appends one matching clear if a status is active. An explicit
or fallback clear already ended that entry. Further reports and repeated
calls to `finish` emit nothing. The application owns write errors, cleanup
and actual delivery. No reader, timer or exit hook is installed here.

## Wire codec

- `osc_target` accepts optional app and id tokens. Each supplied token must
  contain 1–64 ASCII letters, digits or characters from `._/-`.
- `osc_query` and `osc_clear` produce ST-terminated frames. `osc_status`
  encodes against a supplied `OscCapabilities` value. Use these directly
  only when the caller handles negotiation and output gating itself.
- Missing progress omits the field. Zero is explicit and values over
  100 clamp to 100. Unsupported blocked falls back to working, unknown
  kinds are omitted, and unsupported done or error clears the entry.
- Title and message omit control and bidirectional formatting characters.
  Each fits at most 128 cleaned UTF-8 bytes, ending on a scalar boundary.
  Padded Base64 fits the title first, then the message within 511 total
  wire bytes, including the terminator.
- `osc_scanner().feed` expects one isolated reply in one or more chunks.
  The complete response, including BEL or ST, must fit 1,024 bytes.
  Valid lists can contain unknown names. A match requires `working`.
  Extra bytes invalidate the isolated reply. Use the session for mixed
  keyboard and response traffic.

Run `BLOOD_NO_VERDICT_CACHE=1 blood test -k program_status` for byte
fixtures and synthetic transcripts. These tests do not establish support
in a particular emulator or distinguish a reply from identical typed bytes.
