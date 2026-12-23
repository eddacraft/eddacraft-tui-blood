# Driving a screen

Use `eddatui.Screen.new(state, editing, handle)` to keep application state
and input routing together. The caller owns navigation, the clock, the grid
and the [terminal session](session.md). See the
[synthetic screen tests](../pkg/eddatui/event_tests.blood) and
[native probe](../examples/event_probe/main.blood) for working examples.

## Input and drawing

- `editing(state)` returns whether the current focus accepts text.
  `handle(mut state, move event: eddatui.ScreenEvent)` receives one owned
  event. Read the resulting state through `screen.state`.
- Call `screen.input(event, rx)` with a decoded `terminal.Event` and the
  same bytes the decoder used, before compacting or reusing them.
  `.Paste { text }` owns a lossy UTF-8 conversion of the indicated span.
  A span outside the supplied input is ignored. `.Pointer { mouse }` carries
  the decoded mouse event with zero-based cell positions. Handle
  `.Resize { cols, rows }` in state and resize the caller's grid before
  drawing. Terminal capability replies stay with the host.
- `.Key { action }` uses `KeyAction`. Presses and repeats count, releases
  do nothing. Tab and Shift-Tab move forward and backward. In navigation
  mode h, j, k and l mean left, down, up and right. Space toggles and q
  quits. In edit mode these six keys produce literal `.Character { code }`
  events. Dedicated cursor and editing keys retain their meanings. Escape
  requests `.Back`, distinct from `.Quit`. Call `screen.reenter()` once on
  returning to a screen to send `.Reset`. Painting never resets the screen.
- Routing uses the typed code including any shift already applied by the
  decoder. Ctrl+c requests quit in either mode. Other Control chords are
  ignored. Alt and Super do not change the mapping. Character codes are
  Unicode scalars excluding C0, DEL, C1 and the Kitty functional key range
  U+E000 through U+E06E. Paste stays separate from key bindings.
- Call `screen.tick(now_ns)` **once per logical tick**. It records the
  supplied time and sends one `.Tick { now_ns }`. Call
  `screen.draw(mut grid, paint)` as often as settling requires. Each draw
  clears the grid, hides the cursor and calls `paint(state, mut grid, now_ns)`
  with a read-only view and the recorded time (initially zero). It returns
  the focus ID for [frame capture](frames.md).

## Worker events

On POSIX, `eddatui.EventPump.open(capacity)` returns a pump and worker
endpoint. Use a positive capacity for each bounded queue. Check
`pump.status()` before starting work. Zero means success. A negative errno
means opening failed, for example because another pump owns the wake
channel. Consume both endpoints even on failure.

1. Borrow the worker in a scoped task. The UI calls `pump.submit(id)`
   without blocking. False means the work queue is full or closed. The
   worker blocks in `worker.receive()` until a work ID or shutdown.
2. The worker calls `worker.publish(id)` to enqueue a result, waiting for
   capacity if necessary. Only then does it signal the owner's generation
   of the wake channel. Zero means success. A closed result queue returns
   `-EPIPE`. Treat wake errors as terminal for the pump, since the ID may
   already be queued. Keep payloads in application storage keyed by ID.
3. Call `pump.wait_host(mut host, mut screen, ns)` to wait on a borrowed
   active host, or `pump.wait(mut screen, ns)` for worker-only use. Supply
   a relative nanosecond timeout, negative to block indefinitely. Zero
   polls once. On a wake the pump drains the queued IDs in order as
   `.Worker { id }` callbacks. Notifications may coalesce. The return
   value preserves all toolkit wait bits, zero for timeout or negative
   errno for error. Check for errors before interpreting bits. Handle
   `WAIT_INPUT` by reading and decoding host input and `WAIT_RESIZE` by
   querying the host size. Decide when to tick separately.
4. Close the event session with `eddatui.EventPump.close(move pump)`
   **before joining blocked tasks**. This closes both queues and retires
   the wake channel. Unconsumed results are discarded. Join every task,
   then call `eddatui.EventWorker.release(move worker)`. Close the
   terminal host separately. Closing a host alone leaves the pump live.

The executable provides `terminal.TermWakeCtlSys` and `std.os.Libc` for
the owner. Workers need only the shareable `terminal.TermWakeSys` to
publish. The [probe manifest](../examples/event_probe/package.blood)
adds `.Scheduler` for pool tasks. Its Linux `gettid` symbol is solely for
the test observer.

## Verification bounds

`BLOOD_NO_VERDICT_CACHE=1 blood test -k event_trace` runs the synthetic
traces and [Python observer](../tests/event_probe.py). The observer uses
private pipes and a PTY on Linux x86-64. It requires a readable
`/proc/<pid>/task/<tid>/wchan` with named futex waits. For each blocking
direction it observes the identified worker asleep twice before
authorizing close. A five-second watchdog bounds the join and reopening
marker. A separate trace waits after each synchronized burst of 64 IDs,
checks order and requires an idle timeout. These sampled schedules do
not establish arbitrary interleavings or qualify macOS or Windows.
