import { expect, gehe, test } from './fixture'

const bild = (n: string) => `${process.env.BILDER ?? 'test-results'}/${n}.png`

test('Befehlspalette: suchen, ausführen; Esc hält zuerst den fahrenden Arm an', async ({ page }) => {
  await gehe(page, '/?q=0,30,60,0,60,0')
  await page.waitForTimeout(2000)
  await page.keyboard.press('Control+k')
  const feld = page.getByRole('combobox', { name: /Befehl suchen/ })
  await expect(feld).toBeFocused()
  await feld.fill('punkt spei')
  await expect(page.getByRole('listbox').getByRole('option')).toHaveCount(1)
  await page.screenshot({ path: bild('m3_palette') })
  await page.keyboard.press('Enter')
  await expect(page.locator('.punkte li')).toHaveCount(1)

  // Arm wegfahren, Punkt anfahren lassen, während der Fahrt Palette öffnen und Esc drücken
  await page.getByRole('button', { name: 'Nullstellung' }).click()
  await page.getByRole('button', { name: 'Punkt 1 anfahren' }).click()
  await page.waitForTimeout(300)
  await page.keyboard.press('Control+k')
  await page.keyboard.press('Escape')
  await expect(page.getByRole('combobox', { name: /Befehl suchen/ })).toBeVisible() // offen geblieben, Arm angehalten
  const wert = page.locator('.jog .zeile.gelenk').nth(1).locator('.wert')
  const a = await wert.innerText()
  await page.waitForTimeout(400)
  expect(await wert.innerText()).toBe(a)
  await page.keyboard.press('Escape')
  await expect(page.getByRole('combobox', { name: /Befehl suchen/ })).toHaveCount(0)
})

test('Punkt anfahren fährt genau in die gespeicherte Stellung', async ({ page }) => {
  await gehe(page, '/?q=30,40,70,20,50,-30')
  await page.waitForTimeout(2000)
  await page.getByRole('button', { name: 'Punkt hier speichern' }).click()
  await page.getByRole('button', { name: 'Arbeitsstellung' }).click()
  await page.getByRole('button', { name: 'Punkt 1 anfahren' }).click()
  const werte = page.locator('.jog .zeile.gelenk .wert')
  await expect(werte).toHaveText(['30,0°', '40,0°', '70,0°', '20,0°', '50,0°', '−30,0°'], { timeout: 20000 })
})
