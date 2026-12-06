// Prevents additional console window on Windows in release, DO NOT REMOVE!!
#![cfg_attr(not(debug_assertions), windows_subsystem = "windows")]

fn main() {
  // Brücke für KI-Programme (Planung 12.5.5) ganz am Anfang, vor dem Tauri-Builder: startet kein Fenster
  if std::env::args().any(|a| a == "--mcp-stdio") {
    app_lib::bruecke();
    return;
  }
  app_lib::run();
}
