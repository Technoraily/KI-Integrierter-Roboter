import path from 'node:path'
import { expect, gehe, test } from './fixture'

const bild = (n: string) => `${process.env.BILDER ?? 'test-results'}/${n}.png`

test('Aufbauen: Box hinzufügen, Lage als Rechnung eingeben, rückgängig, löschen', async ({ page }) => {
  await gehe(page, '/?q=0,30,60,0,60,0')
  await page.waitForTimeout(2000)
  await page.keyboard.press('2')
  await expect(page.getByRole('heading', { name: 'Zelle' })).toBeVisible()
  await expect(page.locator('.zelle .eintrag')).toHaveCount(1) // Tisch voreingestellt

  await page.getByRole('button', { name: 'Box hinzufügen' }).click()
  await expect(page.locator('.zelle .eintrag')).toHaveCount(2)
  await expect(page.locator('.eigenschaften .namefeld input')).toHaveValue('Box 1')

  const x = page.getByLabel('x in mm')
  await x.fill('120/2+5')
  await x.press('Enter')
  await expect(x).toHaveValue('65')
  await page.getByLabel('H in mm').fill('80')
  await page.getByLabel('H in mm').press('Enter')
  await expect(page.locator('.zelle .eintrag').nth(1)).toContainText('60 × 60 × 80')

  await page.getByRole('heading', { name: 'Zelle' }).click() // Fokus aus dem Feld
  await page.keyboard.press('Control+z')
  await expect(page.locator('.zelle .eintrag').nth(1)).toContainText('60 × 60 × 60')
  await page.keyboard.press('Control+z')
  await expect(x).toHaveValue('260')

  await page.getByRole('button', { name: 'Zylinder hinzufügen' }).click()
  await page.getByRole('button', { name: 'Schutzzone hinzufügen' }).click()
  await expect(page.locator('.zelle .eintrag')).toHaveCount(4)
  await page.getByRole('button', { name: 'nur langsam' }).click()
  await expect(page.locator('.zelle .eintrag').last()).toContainText('nur langsam')
  await page.screenshot({ path: bild('m4_aufbauen') })

  await page.keyboard.press('Delete')
  await expect(page.locator('.zelle .eintrag')).toHaveCount(3)
  await page.keyboard.press('Control+z')
  await expect(page.locator('.zelle .eintrag')).toHaveCount(4)
})

test('Aufbauen: STL in Metern importieren, Einheit wird nachgefragt', async ({ page }) => {
  await gehe(page, '/?q=0,30,60,0,60,0')
  await page.waitForTimeout(2000)
  await page.keyboard.press('2')
  await page.locator('input[type=file]').setInputFiles(path.resolve('tests/e2e/daten/halter_klotz.stl'))
  await expect(page.locator('.meldung')).toContainText('Angenommen: m, also 80 mm')
  await expect(page.locator('.eigenschaften')).toContainText('Grösste Ausdehnung 80 mm')
  await page.getByRole('button', { name: '0,8 mm (Zentimeter)' }).click()
  await expect(page.locator('.eigenschaften')).toContainText('Grösste Ausdehnung 0,8 mm')
  await page.keyboard.press('Control+z')
  await expect(page.locator('.eigenschaften')).toContainText('Grösste Ausdehnung 80 mm')
  await expect(page.locator('.zelle .eintrag').last()).toContainText('halter_klotz.stl')
  await page.getByRole('button', { name: 'Drehen' }).click()
  await page.screenshot({ path: bild('m4_modell') })
})

test('Aufbauen: Objekt in 3D anklicken wählt es aus', async ({ page }) => {
  await gehe(page, '/?q=0,30,60,0,60,0')
  await page.waitForTimeout(2000)
  await page.keyboard.press('2')
  await page.getByRole('button', { name: 'Box hinzufügen' }).click()
  // gross und mitten ins Bild stellen, dann in Ansicht «Oben» genau in die Mitte klicken
  for (const [f, v] of [['x', '0'], ['y', '-350'], ['L', '200'], ['B', '200']] as const) {
    await page.getByLabel(`${f} in mm`).fill(v)
    await page.getByLabel(`${f} in mm`).press('Enter')
  }
  await page.keyboard.press('Escape') // verlässt das Feld
  await page.keyboard.press('Escape') // hebt die Auswahl auf
  await expect(page.locator('.eigenschaften')).toContainText('Nichts gewählt')
  await page.getByRole('button', { name: 'Oben' }).click()
  const c = page.locator('canvas')
  const b = (await c.boundingBox())!
  // Ansicht «Oben» schaut auf (0, 0, 260); y = −350 liegt unterhalb der Bildmitte
  await c.click({ position: { x: b.width / 2, y: b.height / 2 + b.height * 0.31 } })
  await expect(page.locator('.eigenschaften .namefeld input')).toHaveValue('Box 1')
})
