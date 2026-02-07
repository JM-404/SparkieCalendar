use std::process::{Child, Command};
use std::sync::Mutex;

use std::time::Duration;

use tauri::tray::{TrayIconBuilder, TrayIconEvent};
use tauri::{AppHandle, Manager, RunEvent, WebviewUrl, WebviewWindowBuilder};
use tauri_plugin_global_shortcut::{GlobalShortcutExt, ShortcutState};

struct ApiChild(Mutex<Option<Child>>);

fn resolve_project_root() -> Option<std::path::PathBuf> {
    let cwd = std::env::current_dir().ok()?;
    if cwd.ends_with("floating") {
        return cwd.parent().map(|p| p.to_path_buf());
    }
    Some(cwd)
}

fn resolve_python(root: &Option<std::path::PathBuf>) -> String {
    if let Ok(p) = std::env::var("JM_AGENT_PYTHON") {
        return p;
    }
    if let Some(dir) = root {
        let venv = dir.join(".venv").join("bin").join("python3");
        if venv.exists() {
            return venv.to_string_lossy().to_string();
        }
    }
    "python3".to_string()
}

fn start_api_process() -> Option<Child> {
    let root = resolve_project_root();
    let python = resolve_python(&root);

    let mut cmd = Command::new(python);
    cmd.args([
        "-m",
        "backend.cli",
        "serve",
        "--host",
        "127.0.0.1",
        "--port",
        "3078",
    ]);

    if let Some(dir) = root {
        cmd.current_dir(&dir);
        // backend is now at the root, so we add the root to PYTHONPATH
        let src_path = dir; 
        let existing = std::env::var("PYTHONPATH").unwrap_or_default();
        let new_path = if existing.is_empty() {
            src_path.to_string_lossy().to_string()
        } else {
            format!("{}:{}", src_path.to_string_lossy(), existing)
        };
        cmd.env("PYTHONPATH", new_path);
    }

    cmd.spawn().ok()
}

fn stop_api_process(state: &ApiChild) {
    let mut guard = state.0.lock().unwrap();
    if let Some(mut child) = guard.take() {
        let _ = child.kill();
        let _ = child.wait();
    }
}

fn create_floating_window(app: &AppHandle) {
    if app.get_webview_window("floating").is_some() {
        return;
    }

    let _ = WebviewWindowBuilder::new(
        app,
        "floating",
        WebviewUrl::App("index.html?window=floating".into()),
    )
    .title("SparkieAssistant")
    .inner_size(420.0, 520.0)
    .resizable(true)
    .decorations(false)
    .always_on_top(true)
    .skip_taskbar(true)
    .visible(false)
    .build();
}

fn create_mini_window(app: &AppHandle) {
    if app.get_webview_window("mini").is_some() {
        return;
    }

    let _ = WebviewWindowBuilder::new(
        app,
        "mini",
        WebviewUrl::App("index.html?window=mini".into()),
    )
    .title("SparkieHint")
    .inner_size(360.0, 44.0)
    .resizable(false)
    .decorations(false)
    .always_on_top(true)
    .skip_taskbar(true)
    .visible(false)
    .build();
}

fn toggle_floating(app: &AppHandle) {
    if let Some(win) = app.get_webview_window("floating") {
        if win.is_visible().unwrap_or(false) {
            let _ = win.hide();
        } else {
            let _ = win.show();
            let _ = win.set_focus();
        }
    }
}

fn register_shortcuts(app: &AppHandle) {
    let handle = app.clone();
    let _ = app
        .global_shortcut()
        .on_shortcut("CmdOrCtrl+Shift+/", move |app, _shortcut, event| {
            let _ = app;
            if event.state() == ShortcutState::Pressed {
                toggle_floating(&handle);
            }
        });
}

#[allow(dead_code)]
fn show_hint_window(app: &AppHandle) {
    if let Some(win) = app.get_webview_window("mini") {
        let _ = win.show();
        let _ = win.set_focus();
        let handle = app.clone();
        std::thread::spawn(move || {
            std::thread::sleep(Duration::from_millis(2200));
            if let Some(hint) = handle.get_webview_window("mini") {
                let _ = hint.hide();
            }
        });
    }
}

fn show_dashboard_window(app: &AppHandle) {
    if let Some(win) = app.get_webview_window("main") {
        let _ = win.show();
        let _ = win.set_focus();
        return;
    }

    let _ = WebviewWindowBuilder::new(
        app,
        "main",
        WebviewUrl::App("index.html".into()),
    )
    .title("SparkieCalendar")
    .inner_size(1200.0, 800.0)
    .resizable(true)
    .build();
}

fn create_tray_icon(app: &AppHandle) {
    let icon = app.default_window_icon().cloned();
    let mut builder = TrayIconBuilder::new().tooltip("SparkieCalendar").show_menu_on_left_click(false);
    if let Some(icon) = icon {
        builder = builder.icon(icon).icon_as_template(true);
    }
    let _ = builder
        .on_tray_icon_event(|tray, event| {
            if let TrayIconEvent::Click { .. } = event {
                let app = tray.app_handle();
                show_dashboard_window(app);
            }
        })
        .build(app);
}

fn main() {
    tauri::Builder::default()
        .plugin(tauri_plugin_global_shortcut::Builder::new().build())
        .setup(|app| {
            let child = start_api_process();
            app.manage(ApiChild(Mutex::new(child)));

            let handle = app.handle();
            create_floating_window(&handle);
            create_mini_window(&handle);
            register_shortcuts(&handle);
            create_tray_icon(&handle);

            Ok(())
        })
        .build(tauri::generate_context!())
        .expect("error while running tauri application")
        .run(|app_handle, event| match event {
            RunEvent::ExitRequested { .. } | RunEvent::Exit => {
                if let Some(state) = app_handle.try_state::<ApiChild>() {
                    stop_api_process(&state);
                }
            }
            _ => {}
        });
}
