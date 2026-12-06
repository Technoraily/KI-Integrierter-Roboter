import { expect, gehe, test } from './fixture'

const bild = (n: string) => `${process.env.BILDER ?? 'test-results'}/${n}.png`

test('Programmieren: Punkt auf Objekt, Pick&Place, Block, Punkt wandert mit', async ({ page }) => {
  test.setTimeout(90_000)
  await gehe(page, '/?q=0,30,60,0,60,0')
  await page.waitForTimeout(2000)

  // Kiste vor den Arm stellen (Aufbauen)
  await page.keyboard.press('2')
  await page.getByRole('button', { name: 'Box hinzufügen' }).click()
  for (const [f, v] of [['x', '0'], ['y', '-300'], ['L', '120'], ['B', '120'], ['H', '40']] as const) {
    await page.getByLabel(`${f} in mm`).fill(v)
    await page.getByLabel(`${f} in mm`).press('Enter')
  }

  // Programmieren, Reiter Punkte: Punkt per Klick auf die Kiste
  await page.keyboard.press('Escape')
  await page.keyboard.press('3')
  await page.getByRole('tab', { name: /Punkte/ }).click()
  await page.getByRole('button', { name: 'Punkt auf Objekt setzen' }).click()
  await page.getByRole('button', { name: 'Oben' }).click()
  const c = page.locator('canvas')
  const b = (await c.boundingBox())!
  // Ansicht «Oben» schaut auf (0, 0, 260); y = −300 liegt unter der Bildmitte (Rechnung wie in aufbauen.spec)
  await c.click({ position: { x: b.width / 2, y: b.height / 2 + b.height * 0.27 } })
  await expect(page.locator('.punkte .name').first()).toContainText('Box 1 oben')
  await expect(page.locator('.eigenschaften')).toContainText('wandert mit «Box 1»')
  await expect(page.locator('.eigenschaften .problem')).toHaveCount(0) // erreichbar

  // zweiter Punkt: aktuelle Lage
  await page.getByRole('button', { name: 'Punkt hier speichern' }).click()
  await expect(page.locator('.punkte li')).toHaveCount(2)

  // Schritte: Pick&Place von der Kiste zum zweiten Punkt
  await page.getByRole('tab', { name: 'Schritte' }).click()
  await page.getByRole('button', { name: 'Pick&Place hinzufügen' }).click()
  await expect(page.locator('.liste .zeile')).toHaveCount(1)
  await expect(page.locator('.liste .zeile').first()).toContainText('«Box 1 oben» → «Punkt 2»')
  await expect(page.locator('.liste .warn')).toHaveCount(0)
  await page.getByRole('button', { name: /8 Teilschritte/ }).click()
  await expect(page.locator('.teile li')).toHaveCount(8)

  // Block mit Warten darin
  await page.getByRole('button', { name: 'Wiederholen hinzufügen' }).click()
  await page.getByRole('button', { name: 'Warten hinzufügen' }).click()
  await expect(page.locator('.liste .zeile').nth(2)).toContainText('2.1')
  await expect(page.locator('.summe strong')).not.toHaveText('0 s')
  await page.screenshot({ path: bild('m5_programm') })

  // Alt+↑ schiebt den Warten-Schritt aus dem Block hinaus
  await page.keyboard.press('Alt+ArrowUp')
  await expect(page.locator('.liste .zeile').nth(1)).toContainText('warten')

  // Kiste verschieben: der Punkt wandert mit
  await page.keyboard.press('2')
  await page.locator('.zelle .eintrag', { hasText: 'Box 1' }).click()
  await page.getByLabel('x in mm').fill('60')
  await page.getByLabel('x in mm').press('Enter')
  await page.keyboard.press('Escape') // Feld verlassen, sonst landet die «3» im Feld
  await page.keyboard.press('3')
  await page.getByRole('tab', { name: /Punkte/ }).click()
  await expect(page.locator('.punkte .lage').first()).toContainText(/^\s*60 ·/)

  // Punkt löschen → der Schritt meldet ein Problem
  await page.getByRole('tab', { name: 'Schritte' }).click()
  await page.getByRole('tab', { name: /Punkte/ }).click()
  await page.locator('.punkte .name').nth(1).click()
  await page.keyboard.press('Delete')
  await page.getByRole('tab', { name: 'Schritte' }).click()
  // Pick&Place (Ablage fehlt) und der leere Block (Warten wurde hinausgeschoben)
  await expect(page.locator('.liste .warn')).toHaveCount(2)
  await expect(page.locator('.liste .zeile').first().locator('.warn')).toHaveAccessibleName(/Punkt fehlt/)
})
