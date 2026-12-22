pub mod arm;
pub mod mcp;

/// Brücke für KI-Programme (Planung 12.5.5): `roboter-studio --mcp-stdio`, ohne Fenster.
pub fn bruecke() {
  mcp::bruecke();
}

#[cfg_attr(mobile, tauri::mobile_entry_point)]
pub fn run() {
  tauri::Builder::default()
    // Projekte öffnen und speichern (M3): Dateidialog und Dateizugriff
    .plugin(tauri_plugin_dialog::init())
    .plugin(tauri_plugin_fs::init())
    // KI-Schnittstelle (Planung 12.5): standardmässig aus, die Oberfläche schaltet sie ein
    .invoke_handler(tauri::generate_handler![
      mcp::mcp_einschalten,
      mcp::mcp_neuer_schluessel,
      mcp::mcp_status,
      mcp::mcp_bereit,
      mcp::mcp_antwort,
      arm::arm_ports,
      arm::arm_verbinden,
      arm::arm_befehl,
      arm::arm_status
    ])
    .setup(|app| {
      use tauri::Manager;
      app.manage(mcp::McpKern::neu(app.handle().clone()));
      app.manage(arm::Arm::default());
      if cfg!(debug_assertions) {
        app.handle().plugin(
          tauri_plugin_log::Builder::default()
            .level(log::LevelFilter::Info)
            .build(),
        )?;
      }
      Ok(())
    })
    .run(tauri::generate_context!())
    .expect("error while building tauri application");
}
