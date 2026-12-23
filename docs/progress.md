# Progress and activity

Use the same absolute, monotonic `now_ns` for updates, painting and scheduling.
The `ScreenEvent.Tick` timestamp is already in nanoseconds. The widgets own
no clock or timer. You can redraw a frame after a focus or layout change
without advancing the animation.

```blood
let bar = eddatui.ProgressBar.new()
let spinner = eddatui.Spinner.start(.EddaCraft, 0)
let jobs = eddatui.ParallelProgress.new()
let build = jobs.begin("Build", 10, 0)
let checks = jobs.begin("Test", 20, 0)
bar.set(4, 4, 0)
let _ = jobs.report(build, 5, 10, 0)
let _ = jobs.finish(checks, .Passed, 0)

let now = 125_000_000u64
let grid = terminal.new_grid(24, 6)
let theme = eddatui.Theme {}
bar.draw(mut grid, terminal.rect(0, 0, 24, 1), "Overall", theme, now)
spinner.draw(mut grid, terminal.rect(0, 1, 24, 1), "Run", theme, now)
jobs.draw(mut grid, terminal.rect(0, 2, 24, 4), theme, now)
```

At 125 ms the grid reads

```text
Overall: ███████░░░  75%
[=] Run
Overall: █████░░░░░  56%
1/2 done 125ms ETA 41ms
[run] 5/10 125ms Build
[ok] 0ms Test
```

## Counts and estimates

- `set(current, total, now_ns)` updates a single bar. `fraction()` reports the
  target clamped to 0 through 1. A zero total means unknown and displays
  `--%`. A positive total with no work displays `0%`.
- `begin` returns a stable task index. `report` updates both counts. `finish`
  records `.Passed`, `.Failed` or `.Interrupted` and freezes the duration.
  Both updates return false for a missing or finished task. Use
  `task(index, now_ns)` to read the original counts, outcome, elapsed time
  and estimated time remaining. An absent outcome means running.
- `summary(now_ns)` reports the counts by outcome. Elapsed time runs from
  the first start until the last finish. As in the Rust widget, every task
  has equal weight and a terminal outcome contributes one finished task,
  including a failure or interruption. The mean uses unrounded fractions.
  An empty group or any running task with an unknown total leaves the
  overall fraction and ETA unknown.
- ETA uses elapsed time multiplied by `(1 - fraction) / fraction`, rounded to
  the nearest nanosecond. It uses reported work before easing. No estimate
  is available for zero elapsed time, no work, finished work or an estimate
  outside the clock range. The example group is three quarters complete,
  so its ETA is one third of 125 ms.

## Redraws

Single and overall bars use a 250 ms quadratic ease-out. A changed target
starts at the displayed value, or zero after an unknown total. Repeating the
same target preserves the original deadline. Read `display_fraction(now_ns)`
to sample the transition. The percentage truncates to whole points. Labels
yield space to the percentage on narrow rows.

After painting, take the earliest available `next_wake_ns(now_ns)` across
your widgets. Wait for input or that absolute deadline. If all answers are
`.None`, block for input or worker updates. Bars request at most 16 ms
between frames and stop at the target. Elapsed time and ETA refresh on
the next draw and do not request frames themselves. Spinners wake at
90 ms boundaries for `.EddaCraft` and 110 ms for `.Anvil`.

`spinner.stop(now_ns)` freezes its current frame. `bar.cancel()` jumps to
the last reported target. `jobs.cancel(now_ns)` interrupts the remaining
tasks and settles the overall bar immediately. Paint once after these
updates to show the final state.
