//! Headless Rust reference for the dashboard comparison.
use eddacraft_tui::json_render::{self, Catalog, DataContext};
use ratatui::{Terminal, backend::TestBackend};
use serde_json::Value;

fn main() {
    let input: Value = serde_json::from_reader(std::io::stdin()).unwrap();
    let spec = json_render::parse(input["spec"].as_str().unwrap()).unwrap();
    let mut catalog = Catalog::base();
    assert!(catalog.insert("WarningList"));
    json_render::validate(&spec, &catalog).unwrap();
    let mut registry = json_render::base_registry();
    assert!(
        registry
            .register("WarningList", Box::new(warnings::WarningList))
            .is_none()
    );

    let dimension = |name: &str| u16::try_from(input[name].as_u64().unwrap()).unwrap();
    let backend = TestBackend::new(dimension("width"), dimension("height"));
    let mut terminal = Terminal::new(backend).unwrap();
    for state in input["states"].as_array().unwrap() {
        let bound = json_render::bind(&spec, &DataContext::new(state.clone()));
        terminal
            .draw(|frame| json_render::render_spec(&bound, &registry, frame, frame.area()))
            .unwrap();
        let cells: Vec<_> = terminal
            .backend()
            .buffer()
            .content()
            .iter()
            .map(ratatui::buffer::Cell::symbol)
            .collect();
        println!("{}", serde_json::to_string(&cells).unwrap());
    }
}

mod props {
    use eddacraft_tui::json_render::Props;
    use serde_json::Value;

    pub fn array_prop<'a>(props: &'a Props, name: &str) -> &'a [Value] {
        props
            .get(name)
            .and_then(Value::as_array)
            .map_or(&[], Vec::as_slice)
    }
}

// Synthetic renderer. The local consumer run replaces this module.
mod warnings {
    use eddacraft_tui::json_render::{Props, TuiComponent};
    use ratatui::{Frame, layout::Rect, widgets::Paragraph};

    pub struct WarningList;

    impl TuiComponent for WarningList {
        fn render(&self, props: &Props, frame: &mut Frame, area: Rect) {
            let items = super::props::array_prop(props, "warnings");
            let mut lines = Vec::new();
            for (i, item) in items.iter().enumerate() {
                if i + 1 == usize::from(area.height) && items.len() > i + 1 {
                    lines.push(format!("… {} more", items.len() - i));
                    break;
                }
                let marker = match item["severity"].as_str() {
                    Some("error") => "[ ERR ]",
                    Some("warning") => "[ WARN ]",
                    _ => "[ i ]",
                };
                let message = item["message"].as_str().unwrap();
                let location = item["location"].as_str().or(item["file"].as_str());
                let suffix = location.map(|s| format!("  {s}")).unwrap_or_default();
                lines.push(format!("{marker} {message}{suffix}"));
            }
            frame.render_widget(Paragraph::new(lines.join("\n")), area);
        }
    }
}
