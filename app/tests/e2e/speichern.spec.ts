// Nur im Browser: der Ordnerdialog von Windows lässt sich im App-Fenster nicht automatisch bedienen.
import path from 'node:path'
import { expect, gehe, test } from './fixture'

const bild = (n: string) => `${process.env.BILDER ?? 'test-results'}/${n}.png`

// Ordnerwahl nachbilden (der echte Dialog ist in automatischen Tests nicht bedienbar): Dateien im Speicher
test.beforeEach(async ({ page }) => {
  await page.addInitScript(() => {
    // Pfad → Inhalt (Text oder Bytes); Unterordner als «modelle/x.stl»
    const dateien: Record<string, string | ArrayBuffer> = {}
    ;(window as unknown as { __dateien: typeof dateien }).__dateien = dateien
    const ordnerAuf = (name: string, praefix: string): unknown => ({
      name,
      async getDirectoryHandle(n: string) {
        return ordnerAuf(n, `${praefix}${n}/`)
      },
      async getFileHandle(n: string, o?: { create?: boolean }) {
        const pfad = praefix + n
        if (!(pfad in dateien) && !o?.create) throw new DOMException('fehlt', 'NotFoundError')
        return {
          getFile: async () => {
            const d = dateien[pfad]
            return {
              text: async () => (typeof d === 'string' ? d : new TextDecoder().decode(d)),
              arrayBuffer: async () => (typeof d === 'string' ? new TextEncoder().encode(d).buffer : d),
            }
          },
          createWritable: async () => {
            let puffer: string | ArrayBuffer = ''
            return { write: async (t: string | ArrayBuffer) => void (puffer = t), close: async () => void (dateien[pfad] = puffer) }
          },
        }
      },
    })
    ;(window as unknown as { showDirectoryPicker: () => Promise<unknown> }).showDirectoryPicker = async () => ordnerAuf('Testprojekt', '')
    localStorage.clear()
  })
})

test('Punkt speichern, rückgängig, wiederholen, speichern und wieder öffnen', async ({ page }) => {
  await gehe(page, '/?q=0,30,60,0,60,0')
  await page.waitForTimeout(2000)
  await page.getByRole('button', { name: 'Punkt hier speichern' }).click()
  await expect(page.locator('.punkte li')).toHaveCount(1)
  await expect(page.locator('.punkte .name')).toHaveText('Punkt 1')
  await expect(page.getByText('nicht gespeichert')).toBeVisible()

  await page.keyboard.press('Control+z')
  await expect(page.locator('.punkte li')).toHaveCount(0)
  await page.keyboard.press('Control+Shift+z')
  await expect(page.locator('.punkte li')).toHaveCount(1)

  // umbenennen per Doppelklick
  await page.locator('.punkte .name').dblclick()
  await page.locator('.punkte input').fill('Aufnahme')
  await page.keyboard.press('Enter')
  await expect(page.locator('.punkte .name')).toHaveText('Aufnahme')

  await page.keyboard.press('Control+s')
  await expect(page.getByText('Gespeichert in «Testprojekt/projekt.json».')).toBeVisible()
  await expect(page.locator('.stand')).toHaveText('gespeichert')
  const text = await page.evaluate(() => (window as unknown as { __dateien: Record<string, string> }).__dateien['projekt.json'])
  expect(text).toContain('"name": "Aufnahme"')
  expect(text).toContain('"schema": 1')

  // Neues Projekt, dann wieder öffnen
  await page.keyboard.press('Control+n')
  await expect(page.locator('.punkte li')).toHaveCount(0)
  await page.keyboard.press('Control+o')
  await expect(page.locator('.punkte .name')).toHaveText('Aufnahme')
  await expect(page.locator('.stand')).toHaveText('gespeichert')
  await page.screenshot({ path: bild('m3_punkte') })
})


test('Importiertes Modell wird in modelle/ gespeichert und beim Öffnen wieder geladen', async ({ page }) => {
  await gehe(page, '/')
  await page.waitForTimeout(1500)
  await page.keyboard.press('2')
  await page.locator('input[type=file]').setInputFiles(path.resolve('tests/e2e/daten/halter_klotz.stl'))
  await expect(page.locator('.eigenschaften')).toContainText('Grösste Ausdehnung 80 mm')
  await page.keyboard.press('Control+s')
  await expect(page.getByText('Gespeichert in «Testprojekt/projekt.json».')).toBeVisible()
  const namen = await page.evaluate(() => Object.keys((window as unknown as { __dateien: object }).__dateien).sort())
  expect(namen).toEqual(['modelle/halter_klotz.stl', 'projekt.json'])

  await page.keyboard.press('Control+n')
  await expect(page.locator('.zelle .eintrag')).toHaveCount(1)
  await page.keyboard.press('Control+o')
  await expect(page.locator('.zelle .eintrag')).toHaveCount(2)
  await page.locator('.zelle .eintrag').nth(1).click()
  await expect(page.locator('.eigenschaften')).toContainText('Grösste Ausdehnung 80 mm')
  await expect(page.locator('.eigenschaften')).not.toContainText('fehlt')
})
