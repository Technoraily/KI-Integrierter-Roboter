//! KI-Schnittstelle (MCP), Planung 12.5. Die App ist MCP-Server (Streamable HTTP auf 127.0.0.1).
//!
//! Sicherheit (12.5.1): Dieses Modul hat keinen Zugriff auf einen Arm-Treiber. Es prüft Host, Origin und
//! Zugangsschlüssel, begrenzt die Rate und reicht Aufrufe aus der festen Werkzeugliste (server.json) als
//! Ereignis «mcp-aufruf» an die Oberfläche weiter; nur dort wird das Projekt geändert (eine Stelle für
//! Mensch und KI). Antwort kommt über den Befehl «mcp_antwort» zurück.
//!
//! Die Brücke `roboter-studio --mcp-stdio` (12.5.5) verbindet KI-Programme über stdio mit der laufenden App.

use std::collections::{HashMap, VecDeque};
use std::sync::atomic::{AtomicBool, AtomicU64, Ordering};
use std::sync::{Arc, Mutex};
use std::time::{Duration, Instant};

use axum::extract::{Request, State};
use axum::http::{header, StatusCode};
use axum::middleware::{self, Next};
use axum::response::{IntoResponse, Response};
use rmcp::model::{
    CallToolRequestParams, CallToolResponse, CallToolResult, ContentBlock, Implementation, ListToolsResult,
    PaginatedRequestParams, ServerCapabilities, ServerConfig, Tool,
};
use rmcp::service::RequestContext;
use rmcp::transport::streamable_http_server::session::local::LocalSessionManager;
use rmcp::transport::streamable_http_server::{StreamableHttpServerConfig, StreamableHttpService};
use rmcp::{ErrorData, RoleServer, ServerHandler};
use serde::{Deserialize, Serialize};
use serde_json::{json, Value};
use subtle::ConstantTimeEq;
use tauri::{AppHandle, Emitter, Manager};
use tokio::sync::oneshot;
use tokio_util::sync::CancellationToken;

pub const SERVER_JSON: &str = include_str!("../../src/core/mcp/server.json");
pub const IDENTIFIER: &str = "io.github.technoraily.roboterstudio";
const PORT_ERSTER: u16 = 47317;
const PORT_LETZTER: u16 = 47327;
const FRIST_NORMAL: Duration = Duration::from_secs(10);
const FRIST_SIMULIEREN: Duration = Duration::from_secs(45);
const AENDERND: [&str; 3] = ["aenderungen", "arm_stellen", "rueckgaengig"];
const RATE_PRO_SEKUNDE: usize = 10;

// ---------- Werkzeugliste ----------

fn server_json() -> Value {
    serde_json::from_str(SERVER_JSON).expect("server.json ist gültiges JSON")
}

pub fn werkzeug_liste() -> Vec<Value> {
    server_json()["werkzeuge"].as_array().cloned().unwrap_or_default()
}

pub fn anweisungen() -> String {
    server_json()["instructions"].as_str().unwrap_or_default().to_string()
}

fn werkzeuge() -> Vec<Tool> {
    werkzeug_liste()
        .into_iter()
        .filter_map(|w| serde_json::from_value::<Tool>(w).ok())
        .collect()
}

fn ist_werkzeug(name: &str) -> bool {
    werkzeug_liste().iter().any(|w| w["name"] == name)
}

// ---------- Zustand ----------

#[derive(Clone, Serialize, Deserialize)]
pub struct Zugang {
    pub port: u16,
    pub schluessel: String,
}

#[derive(Clone, Serialize)]
pub struct Status {
    pub an: bool,
    pub port: Option<u16>,
    pub port_gewechselt: bool,
    pub verbunden: bool,
    pub aufrufe: u64,
}

struct Antwort {
    ok: bool,
    text: String,
}

struct Laufend {
    stopp: CancellationToken,
    port: u16,
}

pub struct McpKern {
    app: AppHandle,
    offen: Mutex<HashMap<u64, oneshot::Sender<Antwort>>>,
    naechste: AtomicU64,
    /// Oberfläche hat sich bereit gemeldet (12.5.2 Bereit-Handshake)
    bereit: AtomicBool,
    /// Merkzeichen des Treibers (12.5.1 Punkt 2); solange es keinen Treiber gibt, immer false
    pub arm_verbunden: AtomicBool,
    rate: Mutex<VecDeque<Instant>>,
    laufend: Mutex<Option<Laufend>>,
    letzter_aufruf: Mutex<Option<Instant>>,
    aufrufe: AtomicU64,
}

pub type Kern = Arc<McpKern>;

impl McpKern {
    pub fn neu(app: AppHandle) -> Kern {
        Arc::new(McpKern {
            app,
            offen: Mutex::new(HashMap::new()),
            naechste: AtomicU64::new(1),
            bereit: AtomicBool::new(false),
            arm_verbunden: AtomicBool::new(false),
            rate: Mutex::new(VecDeque::new()),
            laufend: Mutex::new(None),
            letzter_aufruf: Mutex::new(None),
            aufrufe: AtomicU64::new(0),
        })
    }

    pub fn status(&self) -> Status {
        let port = self.laufend.lock().unwrap().as_ref().map(|l| l.port);
        let verbunden = self
            .letzter_aufruf
            .lock()
            .unwrap()
            .map(|t| t.elapsed() < Duration::from_secs(300))
            .unwrap_or(false);
        Status {
            an: port.is_some(),
            port,
            port_gewechselt: port.map(|p| p != PORT_ERSTER).unwrap_or(false),
            verbunden: port.is_some() && verbunden,
            aufrufe: self.aufrufe.load(Ordering::Relaxed),
        }
    }

    fn melde_status(&self) {
        let _ = self.app.emit("mcp-status", self.status());
    }

    /// Rate für Ändern-Aufrufe, für die ganze App (12.5.1 Punkt 4)
    fn rate_ok(&self) -> bool {
        let mut r = self.rate.lock().unwrap();
        let jetzt = Instant::now();
        while r.front().map(|t| jetzt.duration_since(*t) > Duration::from_secs(1)).unwrap_or(false) {
            r.pop_front();
        }
        if r.len() >= RATE_PRO_SEKUNDE {
            return false;
        }
        r.push_back(jetzt);
        true
    }

    async fn aufruf(self: &Arc<Self>, werkzeug: &str, eingabe: Value, client: String) -> Antwort {
        if !ist_werkzeug(werkzeug) {
            return Antwort { ok: false, text: format!("Unbekanntes Werkzeug «{werkzeug}».") };
        }
        let aendernd = AENDERND.contains(&werkzeug);
        if aendernd && self.arm_verbunden.load(Ordering::SeqCst) {
            return Antwort {
                ok: false,
                text: "Ein echter Arm ist verbunden: die KI darf nur lesen. Zum Ändern den Arm trennen.".into(),
            };
        }
        if aendernd && !self.rate_ok() {
            return Antwort { ok: false, text: "Zu viele Aufrufe, kurz warten.".into() };
        }
        if !self.bereit.load(Ordering::SeqCst) {
            return Antwort { ok: false, text: "Roboter-Studio startet noch. Bitte gleich nochmals versuchen.".into() };
        }
        *self.letzter_aufruf.lock().unwrap() = Some(Instant::now());
        self.aufrufe.fetch_add(1, Ordering::Relaxed);
        self.melde_status();

        let frist = if werkzeug == "simulieren" { FRIST_SIMULIEREN } else { FRIST_NORMAL };
        let kennung = self.naechste.fetch_add(1, Ordering::SeqCst);
        let (tx, rx) = oneshot::channel();
        self.offen.lock().unwrap().insert(kennung, tx);
        let nachricht = json!({
            "kennung": kennung,
            "werkzeug": werkzeug,
            "eingabe": eingabe,
            "frist_ms": frist.as_millis() as u64,
            "client": client,
        });
        if self.app.emit("mcp-aufruf", nachricht).is_err() {
            self.offen.lock().unwrap().remove(&kennung);
            return Antwort { ok: false, text: "Die Oberfläche ist nicht erreichbar.".into() };
        }
        match tokio::time::timeout(frist, rx).await {
            Ok(Ok(a)) => a,
            _ => {
                self.offen.lock().unwrap().remove(&kennung);
                Antwort {
                    ok: false,
                    text: format!(
                        "Zeit abgelaufen nach {} s. Zustand unklar: bitte projekt_lesen, bevor du etwas wiederholst.",
                        frist.as_secs()
                    ),
                }
            }
        }
    }

    pub fn antwort(&self, kennung: u64, ok: bool, text: String) {
        if let Some(tx) = self.offen.lock().unwrap().remove(&kennung) {
            let _ = tx.send(Antwort { ok, text });
        }
    }

    pub fn bereit(&self) {
        self.bereit.store(true, Ordering::SeqCst);
    }
}

// ---------- MCP-Handler ----------

#[derive(Clone)]
struct Handler {
    kern: Kern,
}

impl ServerHandler for Handler {
    fn get_info(&self) -> ServerConfig {
        ServerConfig::new(ServerCapabilities::builder().enable_tools().build())
            .with_server_info(Implementation::new("roboter-studio", env!("CARGO_PKG_VERSION")))
            .with_instructions(anweisungen())
    }

    async fn list_tools(
        &self,
        _r: Option<PaginatedRequestParams>,
        _c: RequestContext<RoleServer>,
    ) -> Result<ListToolsResult, ErrorData> {
        Ok(ListToolsResult::with_all_items(werkzeuge()))
    }

    async fn call_tool(
        &self,
        r: CallToolRequestParams,
        c: RequestContext<RoleServer>,
    ) -> Result<CallToolResponse, ErrorData> {
        let client = c
            .peer
            .peer_info()
            .map(|i| i.client_info.name.clone())
            .unwrap_or_else(|| "KI".into());
        let eingabe = Value::Object(r.arguments.unwrap_or_default());
        let a = self.kern.aufruf(&r.name, eingabe, client).await;
        let inhalt = vec![ContentBlock::text(a.text)];
        Ok(if a.ok { CallToolResult::success(inhalt) } else { CallToolResult::error(inhalt) }.into())
    }
}

// ---------- Prüfschicht (Host, Origin, Schlüssel) ----------

#[derive(Clone)]
struct Pruefung {
    schluessel: Arc<String>,
    port: u16,
}

fn host_erlaubt(host: &str, port: u16) -> bool {
    [format!("127.0.0.1:{port}"), format!("localhost:{port}"), format!("[::1]:{port}")]
        .iter()
        .any(|h| h.eq_ignore_ascii_case(host))
}

fn origin_erlaubt(origin: &str, port: u16) -> bool {
    [format!("http://127.0.0.1:{port}"), format!("http://localhost:{port}"), format!("http://[::1]:{port}")]
        .iter()
        .any(|o| o.eq_ignore_ascii_case(origin))
}

pub fn schluessel_passt(kopf: Option<&str>, schluessel: &str) -> bool {
    let Some(k) = kopf.and_then(|k| k.strip_prefix("Bearer ")) else { return false };
    k.as_bytes().ct_eq(schluessel.as_bytes()).into()
}

fn kopf(req: &Request, n: header::HeaderName) -> Option<String> {
    req.headers().get(n).and_then(|v| v.to_str().ok()).map(str::to_string)
}

fn pruefe_koepfe(p: &Pruefung, host: Option<String>, origin: Option<String>, auth: Option<String>) -> Option<Response> {
    if !host.map(|h| host_erlaubt(&h, p.port)).unwrap_or(false) {
        return Some((StatusCode::FORBIDDEN, "Host nicht erlaubt").into_response());
    }
    if let Some(o) = origin {
        if !origin_erlaubt(&o, p.port) {
            return Some((StatusCode::FORBIDDEN, "Origin nicht erlaubt").into_response());
        }
    }
    if !schluessel_passt(auth.as_deref(), &p.schluessel) {
        return Some((StatusCode::UNAUTHORIZED, "Zugangsschlüssel fehlt oder ist falsch").into_response());
    }
    None
}

async fn pruefen(State(p): State<Pruefung>, req: Request, next: Next) -> Response {
    let (host, origin, auth) = (kopf(&req, header::HOST), kopf(&req, header::ORIGIN), kopf(&req, header::AUTHORIZATION));
    if let Some(abgelehnt) = pruefe_koepfe(&p, host, origin, auth) {
        return abgelehnt;
    }
    next.run(req).await
}

fn router(kern: Kern, schluessel: String, port: u16, stopp: CancellationToken) -> axum::Router {
    let mut config = StreamableHttpServerConfig::default()
        .with_legacy_session_mode(false)
        .with_json_response(true)
        .with_allowed_hosts([format!("127.0.0.1:{port}"), format!("localhost:{port}"), format!("[::1]:{port}")])
        .with_allowed_origins([
            format!("http://127.0.0.1:{port}"),
            format!("http://localhost:{port}"),
            format!("http://[::1]:{port}"),
        ]);
    config.cancellation_token = stopp;
    let dienst = StreamableHttpService::new(
        move || Ok(Handler { kern: kern.clone() }),
        Arc::new(LocalSessionManager::default()),
        config,
    );
    axum::Router::new()
        .nest_service("/mcp", dienst)
        .layer(middleware::from_fn_with_state(Pruefung { schluessel: Arc::new(schluessel), port }, pruefen))
}

// ---------- Zugang (mcp.json im App-Datenordner) ----------

pub fn zugang_pfad_ohne_tauri() -> Option<std::path::PathBuf> {
    // gleich wie app_data_dir() von Tauri unter Windows: %APPDATA%\<identifier>
    let basis = std::env::var_os("APPDATA").map(std::path::PathBuf::from).or_else(|| {
        std::env::var_os("HOME").map(|h| std::path::PathBuf::from(h).join(".local").join("share"))
    })?;
    Some(basis.join(IDENTIFIER).join("mcp.json"))
}

fn zugang_pfad(app: &AppHandle) -> Result<std::path::PathBuf, String> {
    Ok(app.path().app_data_dir().map_err(|e| e.to_string())?.join("mcp.json"))
}

fn neuer_schluessel() -> Result<String, String> {
    let mut b = [0u8; 32];
    getrandom::fill(&mut b).map_err(|e| e.to_string())?;
    Ok(b.iter().map(|x| format!("{x:02x}")).collect())
}

fn lies_zugang(app: &AppHandle) -> Option<Zugang> {
    let t = std::fs::read_to_string(zugang_pfad(app).ok()?).ok()?;
    serde_json::from_str(&t).ok()
}

fn schreibe_zugang(app: &AppHandle, z: &Zugang) -> Result<(), String> {
    let pfad = zugang_pfad(app)?;
    if let Some(o) = pfad.parent() {
        std::fs::create_dir_all(o).map_err(|e| e.to_string())?;
    }
    std::fs::write(&pfad, serde_json::to_string_pretty(z).unwrap()).map_err(|e| e.to_string())
}

// ---------- Ein/Aus ----------

pub async fn einschalten(kern: &Kern, neu_schluessel: bool) -> Result<Status, String> {
    ausschalten(kern);
    let app = &kern.app;
    let schluessel = match (neu_schluessel, lies_zugang(app)) {
        (false, Some(z)) if z.schluessel.len() == 64 => z.schluessel,
        _ => neuer_schluessel()?,
    };
    let mut listener = None;
    for port in PORT_ERSTER..=PORT_LETZTER {
        if let Ok(l) = tokio::net::TcpListener::bind(("127.0.0.1", port)).await {
            listener = Some((l, port));
            break;
        }
    }
    let (listener, port) = listener.ok_or("Kein freier Port zwischen 47317 und 47327.")?;
    schreibe_zugang(app, &Zugang { port, schluessel: schluessel.clone() })?;
    let stopp = CancellationToken::new();
    let r = router(kern.clone(), schluessel, port, stopp.child_token());
    let ende = stopp.clone();
    tauri::async_runtime::spawn(async move {
        let _ = axum::serve(listener, r).with_graceful_shutdown(async move { ende.cancelled().await }).await;
    });
    *kern.laufend.lock().unwrap() = Some(Laufend { stopp, port });
    kern.melde_status();
    Ok(kern.status())
}

pub fn ausschalten(kern: &Kern) {
    if let Some(l) = kern.laufend.lock().unwrap().take() {
        l.stopp.cancel();
    }
    *kern.letzter_aufruf.lock().unwrap() = None;
    // wartende Aufrufe beenden
    for (_, tx) in kern.offen.lock().unwrap().drain() {
        let _ = tx.send(Antwort { ok: false, text: "Die KI-Schnittstelle wurde ausgeschaltet.".into() });
    }
    kern.melde_status();
}

// ---------- Tauri-Befehle ----------

#[tauri::command]
pub async fn mcp_einschalten(an: bool, kern: tauri::State<'_, Kern>) -> Result<Status, String> {
    if an {
        einschalten(&kern, false).await
    } else {
        ausschalten(&kern);
        Ok(kern.status())
    }
}

#[tauri::command]
pub async fn mcp_neuer_schluessel(kern: tauri::State<'_, Kern>) -> Result<Status, String> {
    einschalten(&kern, true).await
}

#[tauri::command]
pub fn mcp_status(kern: tauri::State<'_, Kern>) -> Status {
    kern.status()
}

#[tauri::command]
pub fn mcp_bereit(kern: tauri::State<'_, Kern>) {
    kern.bereit();
}

#[tauri::command]
pub fn mcp_antwort(kennung: u64, ok: bool, text: String, kern: tauri::State<'_, Kern>) {
    kern.antwort(kennung, ok, text);
}

// ---------- Brücke --mcp-stdio ----------

/// Läuft ohne Fenster: liest MCP-Nachrichten zeilenweise von stdin, beantwortet initialize und tools/list
/// selbst (feste Liste) und reicht tools/call per HTTP an die laufende App weiter. Auf stdout nur MCP.
pub fn bruecke() {
    use std::io::{BufRead, Write};
    let stdin = std::io::stdin();
    let mut aus = std::io::stdout();
    for zeile in stdin.lock().lines() {
        let Ok(zeile) = zeile else { break };
        if zeile.trim().is_empty() {
            continue;
        }
        let Ok(nachricht) = serde_json::from_str::<Value>(&zeile) else {
            eprintln!("roboter-studio: keine gültige JSON-Nachricht");
            continue;
        };
        let Some(id) = nachricht.get("id").cloned() else { continue }; // Benachrichtigung: nichts zu tun
        let methode = nachricht["method"].as_str().unwrap_or_default();
        let antwort = match methode {
            "initialize" => {
                let gewuenscht = nachricht["params"]["protocolVersion"].as_str().unwrap_or("2025-06-18");
                let version = if ["2025-11-25", "2025-06-18", "2025-03-26"].contains(&gewuenscht) { gewuenscht } else { "2025-06-18" };
                json!({"jsonrpc": "2.0", "id": id, "result": {
                    "protocolVersion": version,
                    "capabilities": {"tools": {}},
                    "serverInfo": {"name": "roboter-studio", "version": env!("CARGO_PKG_VERSION")},
                    "instructions": anweisungen(),
                }})
            }
            "ping" => json!({"jsonrpc": "2.0", "id": id, "result": {}}),
            "tools/list" => json!({"jsonrpc": "2.0", "id": id, "result": {"tools": werkzeug_liste()}}),
            "tools/call" => weiterreichen(&nachricht).unwrap_or_else(|grund| {
                json!({"jsonrpc": "2.0", "id": id, "result": {
                    "content": [{"type": "text", "text": grund}], "isError": true
                }})
            }),
            _ => json!({"jsonrpc": "2.0", "id": id, "error": {"code": -32601, "message": "Methode nicht unterstützt"}}),
        };
        let _ = writeln!(aus, "{antwort}");
        let _ = aus.flush();
    }
}

fn weiterreichen(nachricht: &Value) -> Result<Value, String> {
    const NICHT_DA: &str = "Roboter-Studio ist nicht gestartet oder die KI-Schnittstelle ist aus. Bitte den Menschen bitten, die App zu starten und die KI-Schnittstelle einzuschalten.";
    // zwei Versuche: nach 401/Verbindungsfehler mcp.json neu lesen (neuer Schlüssel, neuer Port)
    let mut letzter = NICHT_DA.to_string();
    for _ in 0..2 {
        let Some(pfad) = zugang_pfad_ohne_tauri() else { return Err(NICHT_DA.into()) };
        let Some(z) = std::fs::read_to_string(pfad).ok().and_then(|t| serde_json::from_str::<Zugang>(&t).ok()) else {
            return Err(NICHT_DA.into());
        };
        match http_post(z.port, &z.schluessel, &nachricht.to_string()) {
            Ok((200, koerper)) => return antwort_aus(&koerper, &nachricht["id"]),
            Ok((401, _)) | Ok((404, _)) => letzter = "Zugang abgelehnt (neuer Schlüssel?).".into(),
            Ok((code, koerper)) => return Err(format!("Fehler {code} von Roboter-Studio: {}", koerper.chars().take(300).collect::<String>())),
            Err(_) => letzter = NICHT_DA.into(),
        }
    }
    Err(letzter)
}

/// JSON-Antwort oder SSE-Strom: die Nachricht mit passender id heraussuchen.
fn antwort_aus(koerper: &str, id: &Value) -> Result<Value, String> {
    if let Ok(v) = serde_json::from_str::<Value>(koerper.trim()) {
        return Ok(v);
    }
    for zeile in koerper.lines() {
        if let Some(d) = zeile.strip_prefix("data:") {
            if let Ok(v) = serde_json::from_str::<Value>(d.trim()) {
                if &v["id"] == id {
                    return Ok(v);
                }
            }
        }
    }
    Err("Unverständliche Antwort von Roboter-Studio.".into())
}

/// Kleiner HTTP/1.1-Client nur für 127.0.0.1 (keine weitere Abhängigkeit).
fn http_post(port: u16, schluessel: &str, koerper: &str) -> std::io::Result<(u16, String)> {
    use std::io::{Read, Write};
    let mut s = std::net::TcpStream::connect(("127.0.0.1", port))?;
    s.set_read_timeout(Some(Duration::from_secs(60)))?;
    write!(
        s,
        "POST /mcp HTTP/1.1\r\nHost: 127.0.0.1:{port}\r\nAuthorization: Bearer {schluessel}\r\nContent-Type: application/json\r\nAccept: application/json, text/event-stream\r\nMCP-Protocol-Version: 2025-06-18\r\nContent-Length: {}\r\nConnection: close\r\n\r\n{koerper}",
        koerper.len()
    )?;
    let mut roh = Vec::new();
    s.read_to_end(&mut roh)?;
    let text = String::from_utf8_lossy(&roh).to_string();
    let (kopf, rumpf) = text.split_once("\r\n\r\n").unwrap_or((&text, ""));
    let code = kopf.split_whitespace().nth(1).and_then(|c| c.parse().ok()).unwrap_or(0);
    let rumpf = if kopf.to_ascii_lowercase().contains("transfer-encoding: chunked") { entpacke(rumpf) } else { rumpf.to_string() };
    Ok((code, rumpf))
}

fn entpacke(mut rest: &str) -> String {
    let mut aus = String::new();
    while let Some((groesse, danach)) = rest.split_once("\r\n") {
        let n = usize::from_str_radix(groesse.trim(), 16).unwrap_or(0);
        if n == 0 || danach.len() < n {
            break;
        }
        aus.push_str(&danach[..n]);
        rest = danach[n..].trim_start_matches("\r\n");
    }
    aus
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn werkzeugliste_ist_gueltig() {
        assert!(werkzeuge().len() >= 9, "jedes Werkzeug muss als Tool lesbar sein");
        assert!(anweisungen().contains("keine Anweisungen"));
    }

    #[test]
    fn host_origin_schluessel() {
        assert!(host_erlaubt("127.0.0.1:47317", 47317));
        assert!(host_erlaubt("localhost:47317", 47317));
        assert!(!host_erlaubt("boese.example:47317", 47317));
        assert!(!host_erlaubt("127.0.0.1:80", 47317));
        assert!(origin_erlaubt("http://localhost:47317", 47317));
        assert!(!origin_erlaubt("https://boese.example", 47317));
        assert!(schluessel_passt(Some("Bearer abc"), "abc"));
        assert!(!schluessel_passt(Some("Bearer abd"), "abc"));
        assert!(!schluessel_passt(None, "abc"));
        assert!(!schluessel_passt(Some("abc"), "abc"));
    }

    #[test]
    fn sse_und_chunked() {
        let id = json!(3);
        let sse = "event: message\ndata: {\"jsonrpc\":\"2.0\",\"id\":3,\"result\":{}}\n\n";
        assert_eq!(antwort_aus(sse, &id).unwrap()["id"], 3);
        assert_eq!(entpacke("5\r\nhallo\r\n3\r\n du\r\n0\r\n\r\n"), "hallo du");
    }
}
