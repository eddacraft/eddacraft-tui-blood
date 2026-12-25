//! Rust half of tests/compare.py. Keep the input trace aligned with examples/qualify.
use eddacraft_tui::prelude::*;
use ratatui::{
    Frame, Terminal, TerminalOptions, Viewport,
    backend::CrosstermBackend,
    crossterm::event::{KeyCode, KeyEvent, KeyModifiers},
    layout::Rect,
    widgets::Block,
};
use std::{
    cell::RefCell,
    env, fs,
    io::{self, Write},
    time::Instant,
};

const AREA: Rect = Rect::new(0, 0, 80, 12);
const FRAMES: usize = 40;
const STEP_NS: usize = 16_000_000;

enum Scene {
    Streaming(PretextState),
    Scrolling(Vec<LogEntry>, LogPanelState),
    Overlay(TextInputState, Option<ConfirmState>),
}

impl Scene {
    fn new(name: &str) -> Self {
        match name {
            "streaming" => Self::Streaming(PretextState::new("")),
            "scrolling" => {
                let entries = (0..FRAMES + AREA.height as usize)
                    .map(|i| {
                        LogEntry::new(i.to_string(), "", LogLevel::Info, format!("record {i}"), "")
                    })
                    .collect();
                let mut state = LogPanelState::default();
                state.selected_index = AREA.height as usize - 1;
                Self::Scrolling(entries, state)
            }
            "overlay" => {
                let mut input = TextInputState::default();
                input.value = "Kim".into();
                input.end();
                Self::Overlay(input, None)
            }
            _ => panic!("unknown trace"),
        }
    }

    fn update(&mut self, now_ns: usize) {
        let i = now_ns / STEP_NS;
        let press = |code| KeyHandler::map(KeyEvent::new(code, KeyModifiers::NONE));
        match self {
            Self::Streaming(text) => {
                let sep = if i == 0 {
                    ""
                } else if i % 5 == 0 {
                    "\n"
                } else {
                    " "
                };
                text.append_styled(&format!("{sep}sample {i}"), EddaCraftTheme.status_info());
            }
            Self::Scrolling(entries, state) => {
                if press(KeyCode::Down) == Action::Down {
                    state.scroll_down(entries.len());
                }
            }
            Self::Overlay(_, modal) => {
                let code = if i % 2 == 0 {
                    KeyCode::Enter
                } else {
                    KeyCode::Esc
                };
                match press(code) {
                    Action::Select => *modal = Some(ConfirmState::default()),
                    Action::Back => *modal = None,
                    _ => unreachable!(),
                }
            }
        }
    }

    fn paint(&mut self, frame: &mut Frame) {
        let theme = &EddaCraftTheme;
        match self {
            Self::Streaming(text) => frame.render_stateful_widget(PretextWidget::new(), AREA, text),
            Self::Scrolling(entries, state) => {
                let panel = LogPanel::new(entries, theme)
                    .block(Block::default())
                    .max_visible(AREA.height as usize - 1)
                    .show_filter(false)
                    .show_search(false)
                    .show_help(false);
                frame.render_stateful_widget(panel, AREA, state);
            }
            Self::Overlay(input, modal) => {
                frame.render_widget(Block::bordered().title("Profile"), AREA);
                frame.render_widget("Name", Rect::new(2, 1, 4, 1));
                frame.render_stateful_widget(TextInput::new(theme), Rect::new(7, 1, 71, 1), input);
                if let Some(state) = modal {
                    let layer = Layer::new(|f, area, t| {
                        let confirm = Confirm::new("Save profile?", t)
                            .block(Block::bordered().title("Review"));
                        f.render_stateful_widget(confirm, area, state);
                    })
                    .placement(Placement::Center {
                        width: 40,
                        height: 8,
                    });
                    OverlayStack::new(theme)
                        .push(layer)
                        .render_to_frame(frame, AREA);
                } else {
                    frame.set_cursor_position((7 + input.cursor() as u16, 1));
                }
            }
        }
    }
}

// Collect a complete ANSI frame before writing to the pipe, as in Blood.
// Cursor restoration on Terminal drop stays in this buffer outside the trace.
struct Wire<'a>(&'a RefCell<Vec<u8>>);

impl Write for Wire<'_> {
    fn write(&mut self, bytes: &[u8]) -> io::Result<usize> {
        self.0.borrow_mut().write(bytes)
    }

    fn flush(&mut self) -> io::Result<()> {
        Ok(())
    }
}

fn cpu_ns() -> u64 {
    let mut stamp = libc::timespec {
        tv_sec: 0,
        tv_nsec: 0,
    };
    // SAFETY: writable timespec, checked Linux process-clock call.
    assert_eq!(
        unsafe { libc::clock_gettime(libc::CLOCK_PROCESS_CPUTIME_ID, &mut stamp) },
        0
    );
    stamp.tv_sec as u64 * 1_000_000_000 + stamp.tv_nsec as u64
}

fn main() -> io::Result<()> {
    let name = env::var("EDDATUI_QUALIFY").unwrap();
    let replay = env::var("EDDATUI_COMPARE").unwrap() == "replay";
    let mut scene = Scene::new(&name);
    let wire = RefCell::new(Vec::new());
    let mut terminal = Terminal::with_options(
        CrosstermBackend::new(Wire(&wire)),
        TerminalOptions {
            viewport: Viewport::Fixed(AREA),
        },
    )?;
    let mut stdout = io::stdout().lock();
    let mut samples = Vec::with_capacity(FRAMES);
    let before = cpu_ns();
    for i in 0..FRAMES {
        let start = Instant::now();
        wire.borrow_mut().clear();
        scene.update(i * STEP_NS);
        let frame = terminal.draw(|f| scene.paint(f))?;
        let bytes = wire.borrow();
        stdout.write_all(&bytes)?;
        stdout.flush()?;
        samples.push((start.elapsed().as_nanos(), bytes.len()));
        if replay {
            for y in 0..AREA.height {
                let row: String = (0..AREA.width)
                    .map(|x| frame.buffer[(x, y)].symbol())
                    .collect();
                eprintln!("{i} {y} {row}");
            }
        }
    }
    let cpu = cpu_ns() - before;
    for (i, (ns, size)) in samples.iter().enumerate() {
        eprintln!("{name} {i} {ns} {size}");
    }
    let status = fs::read_to_string("/proc/self/status")?;
    let peak = status
        .lines()
        .find(|line| line.starts_with("VmHWM:"))
        .unwrap();
    eprintln!("frames {}x{} {cpu} {peak}", AREA.width, AREA.height);
    Ok(())
}
