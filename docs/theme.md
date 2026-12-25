# Semantic themes and badges

Start with `Theme {}` for the eddacraft palette. Set individual fields
in a struct literal to override them. `unbranded_theme()` uses the terminal's
default foreground and background, standard ANSI colours and no shell
wordmarks. `Chrome.Unbranded` removes the wordmarks independently of the
palette. The shell still reserves the first and last rows for title and hints.

```blood
let grid = terminal.new_grid(48, 6)
let theme = eddatui.unbranded_theme()
theme.info = terminal.ansi(6)
let area = eddatui.render_shell(mut grid, "Review", "q quit", theme, .Unbranded, .Ansi16)
eddatui.status_badge(mut grid, area, 0, .Running, theme, .Ansi16, "Checking")
eddatui.status_badge(mut grid, area, 1, .Skipped, theme, .Ansi16)
```

## Resolve a role

Use `eddatui.adapt_style(theme.role_style(.Highlight), depth)` to select
a role and then apply the [output colour depth](shell.md#resolve-colour-depth).
The styled foreground and background come from these theme fields.

| Role | Foreground | Background | Attribute |
| --- | --- | --- | --- |
| Primary | fg | bg | — |
| Secondary, Muted, Unknown | muted | default | — |
| Disabled | text_disabled | default | — |
| Accent | accent | default | bold |
| Highlight | bg | accent | bold |
| HighlightInactive | fg | border | bold |
| Success, Error, Warning, Info | matching colour | default | bold |
| Blocked | bg | error | bold |
| BorderSubtle | border | default | — |
| BorderEmphasis | accent | default | — |
| BorderInteractive | border_interactive | default | — |
| Surface, Overlay | fg | surface or overlay | — |

As in the Rust theme, `text_secondary` is a separate palette colour for
secondary text. The established `Secondary` role still resolves to muted.

## Badge meanings

`status_badge` accepts a final label override. An empty string selects the
default. The badge sanitises the label, keeps its marker and clips to one
content row. Use `status.marker()` and `status.severity_style(theme)` to
reuse the same markers and styles as [toasts](../pkg/eddatui/toast.blood).

| Status | Default rendering | Role |
| --- | --- | --- |
| Success | `[ OK ] Passed` | Success |
| Error or legacy Failed | `[ ERR ] Failed` | Error |
| Warning | `[ WARN ] Warning` | Warning |
| Info | `[ i ] Info` | Info |
| Running | `[ .. ] Running` | Info |
| Skipped | `[ N/A ] Skipped` | Muted |
| Blocked | `[ BLOCKED ] Blocked` | Blocked |
| Unknown | `[ ?? ] Unknown` | Unknown |

Run `blood test -k shell_theme` and `blood test -k toast_stack` for
the rendering and palette checks.
