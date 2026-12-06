// Nur im Browser: der Ordnerdialog von Windows lässt sich im App-Fenster nicht automatisch bedienen.
import { expect, gehe, test } from './fixture'

const bild = (n: string) => `${process.env.BILDER ?? 'test-results'}/${n}.png`

// Ordnerwahl nachbilden (der echte Dialog ist in automatischen Tests nicht bedienbar): Dateien im Speicher
test.beforeEach(async ({ page }) => {
  await page.addInitScript(() => {
    const dateien: Record<string, string> = {}
    ;(window as unknown as { __dateien: typeof dateien }).__dateien = dateien
    const ordner = {
      name: 'Testprojekt',
      async getFileHandle(name: string, o?: { create?: boolean }) {
        if (!(name in dateien) && !o?.create) throw new DOMException('fehlt', 'NotFoundError')
        return {
          getFile: async () => ({ text: async () => dateien[name] }),
          createWritable: async () => {
            let puffer = ''
            return { write: async (t: string) => void (puffer = t), close: async () => void (dateien[name] = puffer) }
          },
        }
      },
    }
    ;(window as unknown as { showDirectoryPicker: () => Promise<typeof ordner> }).showDirectoryPicker = async () => ordner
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

