/**
 * Projekt als Ordner (Planung 11.1): <Ordner>/projekt.json, später modelle/, vorschau.png.
 * Im Tauri-Fenster über Dateidialog und Dateizugriff (Plugins dialog und fs), im Browser über die
 * Ordnerwahl von Chromium/Edge (File System Access). Wiederherstellung (Autospeichern alle 60 s)
 * liegt im App-Datenordner bzw. im Browser-Speicher, nie im Projektordner (sonst verwirrt es git).
 */

export interface Ort {
  /** Anzeige, z. B. Ordnername */
  name: string
  /** Tauri: Pfad des Ordners; Browser: Ordner-Handle */
  ziel: string | FileSystemDirectoryHandle
}

export const DATEI = 'projekt.json'
export const istTauri = () => '__TAURI_INTERNALS__' in window

type Fenster = Window & { showDirectoryPicker?: (o?: { mode?: string; id?: string }) => Promise<FileSystemDirectoryHandle> }

/** Ordner wählen; null = abgebrochen. Wirft, wenn dieser Browser keine Ordner kann. */
export async function ordnerWaehlen(titel: string): Promise<Ort | null> {
  if (istTauri()) {
    const { open } = await import('@tauri-apps/plugin-dialog')
    const pfad = await open({ directory: true, title: titel })
    if (typeof pfad !== 'string') return null
    return { name: pfad.split(/[\/]/).filter(Boolean).at(-1) ?? pfad, ziel: pfad }
  }
  const w = window as Fenster
  if (!w.showDirectoryPicker) throw new Error('Dieser Browser kann keine Ordner öffnen. Bitte das App-Fenster oder Edge/Chrome verwenden.')
  try {
    const h = await w.showDirectoryPicker({ mode: 'readwrite', id: 'roboter-projekt' })
    return { name: h.name, ziel: h }
  } catch (e) {
    if ((e as DOMException).name === 'AbortError') return null
    throw e
  }
}

const pfadIn = (ordner: string, datei: string) => `${ordner.replace(/[\/]+$/, '')}/${datei}`

export async function lesen(ort: Ort, datei = DATEI): Promise<string | null> {
  if (typeof ort.ziel === 'string') {
    const fs = await import('@tauri-apps/plugin-fs')
    const pfad = pfadIn(ort.ziel, datei)
    if (!(await fs.exists(pfad))) return null
    return fs.readTextFile(pfad)
  }
  try {
    const f = await ort.ziel.getFileHandle(datei)
    return (await f.getFile()).text()
  } catch (e) {
    if ((e as DOMException).name === 'NotFoundError') return null
    throw e
  }
}

export async function schreiben(ort: Ort, text: string, datei = DATEI): Promise<void> {
  if (typeof ort.ziel === 'string') {
    const fs = await import('@tauri-apps/plugin-fs')
    await fs.writeTextFile(pfadIn(ort.ziel, datei), text)
    return
  }
  const f = await ort.ziel.getFileHandle(datei, { create: true })
  const s = await f.createWritable()
  await s.write(text)
  await s.close()
}

// ---------- Wiederherstellung ----------

const SCHLUESSEL = 'roboter-studio.wiederherstellung'
const WH_DATEI = 'wiederherstellung.json'

export interface Sicherung {
  zeit: string // ISO
  ort: string | null // Anzeigename des Projektordners
  text: string
}

export async function sicherungSchreiben(s: Sicherung): Promise<void> {
  const text = JSON.stringify(s)
  if (istTauri()) {
    const fs = await import('@tauri-apps/plugin-fs')
    await fs.mkdir('', { baseDir: fs.BaseDirectory.AppData, recursive: true }).catch(() => {})
    await fs.writeTextFile(WH_DATEI, text, { baseDir: fs.BaseDirectory.AppData })
    return
  }
  localStorage.setItem(SCHLUESSEL, text)
}

export async function sicherungLesen(): Promise<Sicherung | null> {
  try {
    let text: string | null
    if (istTauri()) {
      const fs = await import('@tauri-apps/plugin-fs')
      text = (await fs.exists(WH_DATEI, { baseDir: fs.BaseDirectory.AppData })) ? await fs.readTextFile(WH_DATEI, { baseDir: fs.BaseDirectory.AppData }) : null
    } else text = localStorage.getItem(SCHLUESSEL)
    return text ? (JSON.parse(text) as Sicherung) : null
  } catch {
    return null
  }
}

export async function sicherungLoeschen(): Promise<void> {
  if (istTauri()) {
    const fs = await import('@tauri-apps/plugin-fs')
    await fs.remove(WH_DATEI, { baseDir: fs.BaseDirectory.AppData }).catch(() => {})
    return
  }
  localStorage.removeItem(SCHLUESSEL)
}
