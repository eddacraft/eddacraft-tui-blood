# Blood port integration results

Each row records the revision on `main` after rebase. The Git trees of
the reviewed commits and their integrated counterparts matched. The
Blood column counts passing tests on Linux x86-64 at that step. The
suite grows across rows, so the counts overlap. Each run also passed
two Python consumer checks. No selected Blood tests were skipped or
refused. See the [native matrix](../../docs/qualification.md) for the
other target combinations and live console observations.

| PR | Work items | Integrated | Blood | Evidence |
| --- | --- | --- | ---: | --- |
| [#2](https://github.com/eddacraft/eddacraft-tui-blood/pull/2) | BASE-001 | `b5eb645` | 1 | Local smoke only |
| [#4](https://github.com/eddacraft/eddacraft-tui-blood/pull/4) | BASE-002, BASE-003 | `8aaaf69` | 7 | [Run 51260909381](https://github.com/eddacraft/eddacraft-tui-blood/actions/runs/51260909381) |
| [#5](https://github.com/eddacraft/eddacraft-tui-blood/pull/5) | BASE-004, SPEC-001 | `7107d91` | 24 | [Run 51262802480](https://github.com/eddacraft/eddacraft-tui-blood/actions/runs/51262802480) |
| [#6](https://github.com/eddacraft/eddacraft-tui-blood/pull/6) | TERM-001, TEXT-001 | `eaf6d08` | 33 | [Run 51264368932](https://github.com/eddacraft/eddacraft-tui-blood/actions/runs/51264368932) |
| [#7](https://github.com/eddacraft/eddacraft-tui-blood/pull/7) | SPEC-002, FLOW-001 | `9d1758d` | 53 | [Run 51266163498](https://github.com/eddacraft/eddacraft-tui-blood/actions/runs/51266163498) |
| [#8](https://github.com/eddacraft/eddacraft-tui-blood/pull/8) | TERM-002, TEXT-002 | `897c4f3` | 69 | [Run 51268290199](https://github.com/eddacraft/eddacraft-tui-blood/actions/runs/51268290199) |
| [#9](https://github.com/eddacraft/eddacraft-tui-blood/pull/9) | SPEC-003, TERM-005 | `aaea84d` | 91 | [Run 51270252507](https://github.com/eddacraft/eddacraft-tui-blood/actions/runs/51270252507) |
| [#10](https://github.com/eddacraft/eddacraft-tui-blood/pull/10) | TEXT-003, TERM-004 | `a66dc67` | 103 | [Run 51271364816](https://github.com/eddacraft/eddacraft-tui-blood/actions/runs/51271364816) |
| [#11](https://github.com/eddacraft/eddacraft-tui-blood/pull/11) | QUAL-001, TERM-003 | `9628475` | 111 | [Run 51273774087](https://github.com/eddacraft/eddacraft-tui-blood/actions/runs/51273774087) |
| [#12](https://github.com/eddacraft/eddacraft-tui-blood/pull/12) | MEDIA-001, MEDIA-002 | `963f509` | 129 | [Run 51274898496](https://github.com/eddacraft/eddacraft-tui-blood/actions/runs/51274898496) |
| [#13](https://github.com/eddacraft/eddacraft-tui-blood/pull/13) | KIT-001, KIT-003 | `61c5992` | 142 | [Run 51276707012](https://github.com/eddacraft/eddacraft-tui-blood/actions/runs/51276707012) |
| [#14](https://github.com/eddacraft/eddacraft-tui-blood/pull/14) | KIT-005, SPEC-004 | `448abcb` | 169 | [Run 51278576072](https://github.com/eddacraft/eddacraft-tui-blood/actions/runs/51278576072) |
| [#15](https://github.com/eddacraft/eddacraft-tui-blood/pull/15) | KIT-002, KIT-004 | `38fdd15` | 190 | [Run 51280984676](https://github.com/eddacraft/eddacraft-tui-blood/actions/runs/51280984676) |
| [#16](https://github.com/eddacraft/eddacraft-tui-blood/pull/16) | FLOW-002, MEDIA-003 | `9f60a8d` | 211 | [Run 51283097252](https://github.com/eddacraft/eddacraft-tui-blood/actions/runs/51283097252) |
| [#17](https://github.com/eddacraft/eddacraft-tui-blood/pull/17) | QUAL-002, FLOW-003 | `d694e40` | 223 | [Run 51285873834](https://github.com/eddacraft/eddacraft-tui-blood/actions/runs/51285873834) |
| [#18](https://github.com/eddacraft/eddacraft-tui-blood/pull/18) | QUAL-003 | `6e6daa7` | 223 | [Run 51288054644](https://github.com/eddacraft/eddacraft-tui-blood/actions/runs/51288054644) |
| [#20](https://github.com/eddacraft/eddacraft-tui-blood/pull/20) | PAR-001, PAR-002 | `c7993ee` | 224 | [Run 51829245330](https://github.com/eddacraft/eddacraft-tui-blood/actions/runs/51829245330) |
| [#21](https://github.com/eddacraft/eddacraft-tui-blood/pull/21) | PAR-003, PAR-004 | `aa765f6` | 235 | [Run 51830853374](https://github.com/eddacraft/eddacraft-tui-blood/actions/runs/51830853374) |
| [#22](https://github.com/eddacraft/eddacraft-tui-blood/pull/22) | PAR-005 | `276a006` | 235 | [Run 51832070135](https://github.com/eddacraft/eddacraft-tui-blood/actions/runs/51832070135) |

The first change predates the workflow. Its local check used
`blood test -k package_smoke`. The remaining rows link to the pull
request runs, which check GitHub's test merge. The deliberately failing
[workflow control](https://github.com/eddacraft/eddacraft-tui-blood/pull/3)
was closed without merging.

An early setup check caught a missing package fetch step in the guide.
The first combined component and status run exceeded a terminal test
timeout. Building each disposable probe in one pass kept the original
limit. In the editor and toast change, a narrower parent clip could
drop part of a joined glyph even after the original suite passed.
The corrected run includes both clip edges.

The [comparison](../../docs/compare.md) uses identical inputs. Scrolling
and overlay text differ across implementations. The [dashboard
comparison](../../docs/dashboard.md) records glyph differences and
small-screen clipping. The [platform checks](../../docs/platforms.md)
cover six targets with different scopes. In the first platform run the
macOS PTY observer saw kernel-maintained state. The revised observer
passed all four comparisons. Two local process probes timed out once.
The unchanged platform suite passed all 235 tests on retry. Two later
clean installation attempts also hit the 30-second probe deadline.
The installation check now limits build parallelism to two jobs and
keeps the same test inventory and deadlines.
