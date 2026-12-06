/**
 * page-Fixture für beide Projekte.
 * «app»: startet src-tauri/target/debug/roboter-studio.exe mit offenem Debug-Anschluss von WebView2
 * (WEBVIEW2_ADDITIONAL_BROWSER_ARGUMENTS) und hängt Playwright an das echte Fenster. Kein Zusatz-Download.
 * Die Wiederherstellungsdatei der App im Benutzerordner wird vorher beiseitegelegt und danach
 * zurückgestellt, damit Tests keine fremde Sicherung hinterlassen.
 */
import { test as basis, chromium, type Page } from '@playwright/test'
import { spawn } from 'node:child_process'
import { existsSync, renameSync, rmSync } from 'node:fs'
import path from 'node:path'

const EXE = path.resolve('src-tauri/target/debug/roboter-studio.exe')
const PORT = 9333
const ADRESSE = 'http://localhost:5173'
const SICHERUNG = path.join(process.env.APPDATA ?? '', 'io.github.technoraily.roboterstudio', 'wiederherstellung.json')

async function warte<T>(versuch: () => Promise<T | undefined>, ms = 30000): Promise<T> {
  const ende = Date.now() + ms
  while (Date.now() < ende) {
    try {
      const x = await versuch()
      if (x) return x
    } catch {
      /* noch nicht bereit */
    }
    await new Promise((r) => setTimeout(r, 250))
  }
  throw new Error('Zeit abgelaufen beim Warten auf das App-Fenster')
}

/** Seite der App laden; Pfad relativ wie «/?q=0,30,60,0,60,0». */
export const gehe = (page: Page, pfad: string) => page.goto(ADRESSE + pfad)

export const test = basis.extend<{ page: Page }>({
  page: async ({ channel, launchOptions, viewport, colorScheme }, use, info) => {
    if (info.project.name !== 'app') {
      const browser = await chromium.launch({ channel, ...launchOptions })
      const ctx = await browser.newContext({ viewport, colorScheme })
      await use(await ctx.newPage())
      await browser.close()
      return
    }
    if (!existsSync(EXE)) throw new Error(`App fehlt: ${EXE}. Zuerst «cargo build» in src-tauri.`)
    const hatteSicherung = existsSync(SICHERUNG)
    if (hatteSicherung) renameSync(SICHERUNG, SICHERUNG + '.vor-test')
    const app = spawn(EXE, [], {
      env: { ...process.env, WEBVIEW2_ADDITIONAL_BROWSER_ARGUMENTS: `--remote-debugging-port=${PORT}` },
      stdio: 'ignore',
    })
    try {
      const browser = await warte(async () => chromium.connectOverCDP(`http://127.0.0.1:${PORT}`))
      const page = await warte(async () => browser.contexts()[0]?.pages().find((p) => p.url().startsWith(ADRESSE)))
      await use(page)
      await browser.close().catch(() => {})
    } finally {
      app.kill()
      await new Promise((r) => setTimeout(r, 500))
      rmSync(SICHERUNG, { force: true })
      if (hatteSicherung) renameSync(SICHERUNG + '.vor-test', SICHERUNG)
    }
  },
})

export { expect } from '@playwright/test'
