/**
 * Prüft, dass sich die App beim Schliessen des Fensters wirklich beendet, auch mit verbundenem Arm.
 * Aufruf aus app/ (App geschlossen, vite läuft auf 5173): node tools/schliessen-test.mjs [ohne|steht|faehrt|haengt …]
 * Benutzt nur den simulierten Arduino.
 */
import { chromium } from '@playwright/test'
import { execFileSync, spawn } from 'node:child_process'
import { existsSync, readdirSync, readFileSync, renameSync, rmSync } from 'node:fs'
import path from 'node:path'

const EXE = path.resolve('src-tauri/target/debug/roboter-studio.exe')
const SICH = path.join(process.env.APPDATA, 'io.github.technoraily.roboterstudio', 'wiederherstellung.json')
const warte = (ms) => new Promise((r) => setTimeout(r, ms))
const LOGS = path.join(process.env.LOCALAPPDATA, 'io.github.technoraily.roboterstudio', 'logs')
const letztes = () => readFileSync(path.join(LOGS, readdirSync(LOGS).filter((f) => /^arm_\d+\.log$/.test(f)).sort().at(-1)), 'utf8').trim().split('\n').at(-1).trim()
let schlecht = 0
const hatte = existsSync(SICH)
if (hatte) renameSync(SICH, SICH + '.vor-test')
try {
  for (const fall of process.argv.slice(2).length ? process.argv.slice(2) : ['ohne', 'steht', 'faehrt', 'haengt']) {
    const app = spawn(EXE, [], { env: { ...process.env, ...(fall === 'haengt' && { RS_TEST_HAENGT: '1' }), WEBVIEW2_ADDITIONAL_BROWSER_ARGUMENTS: '--remote-debugging-port=9333' }, stdio: 'ignore' })
    let ende = 0
    app.on('exit', () => (ende = Date.now()))
    let page
    for (let i = 0; i < 80 && !page; i++) {
      await warte(250)
      const b = await chromium.connectOverCDP('http://127.0.0.1:9333').catch(() => null)
      page = b?.contexts()[0]?.pages().find((p) => p.url().startsWith('http://localhost:5173'))
    }
    if (!page) throw new Error('kein App-Fenster')
    await warte(1500)
    if (fall !== 'ohne') {
      await page.keyboard.press('1')
      await page.getByLabel('Anschluss').selectOption('simulation')
      await page.getByRole('button', { name: 'Verbinden', exact: true }).click()
      await page.getByTestId('j1-winkel').waitFor({ timeout: 10000 })
      if (fall === 'faehrt') {
        await page.getByRole('radio', { name: '1 °/s', exact: true }).click()
        await page.getByLabel('Ziel in °').fill('9')
        await page.getByLabel('Ziel in °').press('Enter')
        await page.getByRole('button', { name: 'Hinfahren' }).click()
      }
      await warte(1000)
    }
    const zu = Date.now()
    execFileSync('powershell', ['-NoProfile', '-Command', `[void](Get-Process -Id ${app.pid}).CloseMainWindow()`])
    for (let i = 0; i < 40 && !ende; i++) await warte(250)
    console.log(fall.padEnd(7), ende ? `beendet nach ${((ende - zu) / 1000).toFixed(1)} s, Code ${app.exitCode}` : 'HAENGT nach 10 s')
    if (ende && fall !== 'ohne') {
      console.log('        Protokoll:', letztes())
      if (!letztes().includes('Getrennt, J1 steht')) schlecht++
    }
    if (!ende) { schlecht++; app.kill(); await warte(500) }
  }
} finally {
  await warte(500)
  rmSync(SICH, { force: true })
  if (hatte) renameSync(SICH + '.vor-test', SICH)
}
process.exit(schlecht ? 1 : 0)
