import { expect, test } from '@playwright/test'

// Bilder landen in test-results/ oder im Ordner aus der Umgebungsvariable BILDER
const bild = (n: string) => `${process.env.BILDER ?? 'test-results'}/${n}.png`
// Der Testbrowser rendert ohne Grafikkarte (ca. 10 Bilder/s mit dem Fusion-Modell); der Jog begrenzt
// die Zeit pro Bild auf 0,05 s, darum fährt er hier langsamer als eingestellt. Erst laden lassen, länger halten.
const laden = 2500
const zahl = (s: string) => Number(s.replace('−', '-').replace(',', '.').replace(/[^\d.-]/g, ''))

test('Gelenk halten bewegt den Arm, Loslassen hält an', async ({ page }) => {
  await page.goto('/?q=0,30,60,0,60,0')
  await page.waitForTimeout(laden)
  const wert = page.locator('.jog .zeile').nth(0).locator('.wert')
  await expect(wert).toHaveText(/0,0/)
  const plus = page.getByRole('button', { name: 'J1 plus' })
  await plus.hover()
  await page.mouse.down()
  await page.waitForTimeout(1500)
  await page.mouse.up()
  await page.waitForTimeout(500)
  const a = zahl(await wert.innerText())
  await page.waitForTimeout(300)
  const b = zahl(await wert.innerText())
  expect(a).toBeGreaterThan(5) // 15 °/s bei 50 %
  expect(b).toBe(a) // steht still
  await page.screenshot({ path: bild('m2_gelenk') })
})

test('Gerade fahren: z hoch, x und y bleiben', async ({ page }) => {
  await page.goto('/?q=0,30,60,0,60,0')
  await page.waitForTimeout(laden)
  await page.getByRole('radio', { name: 'Gerade (x y z)' }).click()
  const werte = page.locator('.jog .zeile .wert')
  const vorher = await werte.allInnerTexts()
  await page.getByRole('button', { name: 'z plus', exact: true }).hover()
  await page.mouse.down()
  await page.waitForTimeout(1500)
  await page.mouse.up()
  await page.waitForTimeout(500)
  const nachher = await werte.allInnerTexts()
  expect(nachher[0]).toBe(vorher[0])
  expect(nachher[1]).toBe(vorher[1])
  expect(zahl(nachher[2]) - zahl(vorher[2])).toBeGreaterThan(20)
  await page.screenshot({ path: bild('m2_gerade') })
})

test('Nullstellung: gerade fahren meldet die Singularität', async ({ page }) => {
  await page.goto('/')
  await page.getByRole('radio', { name: 'Gerade (x y z)' }).click()
  await page.getByRole('button', { name: 'x plus', exact: true }).hover()
  await page.mouse.down()
  await page.waitForTimeout(300)
  await page.mouse.up()
  await expect(page.locator('.meldung')).toContainText('Hand zu gerade')
  await page.screenshot({ path: bild('m2_meldung') })
})
