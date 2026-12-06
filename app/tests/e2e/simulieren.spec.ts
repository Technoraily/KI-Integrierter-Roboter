import { expect, gehe, test } from './fixture'

const bild = (n: string) => `${process.env.BILDER ?? 'test-results'}/${n}.png`

test('Simulieren: Prüfung, Zeitleiste, Abspielen, Kollision sperrt Ausführen', async ({ page }) => {
  test.setTimeout(120_000)
  await gehe(page, '/?q=0,30,60,0,60,0')
  await page.waitForTimeout(2000)

  // Kiste vor dem Arm, Punkt darauf, zweiter Punkt hier, Pick&Place
  await page.keyboard.press('2')
  await page.getByRole('button', { name: 'Box hinzufügen' }).click()
  for (const [f, v] of [['x', '0'], ['y', '-300'], ['L', '120'], ['B', '120'], ['H', '40']] as const) {
    await page.getByLabel(`${f} in mm`).fill(v)
    await page.getByLabel(`${f} in mm`).press('Enter')
  }
  await page.keyboard.press('Escape')
  await page.keyboard.press('Escape')
  await page.keyboard.press('3')
  await page.getByRole('tab', { name: /Punkte/ }).click()
  await page.getByRole('button', { name: 'Punkt auf Objekt setzen' }).click()
  await page.getByRole('button', { name: 'Oben' }).click()
  const c = page.locator('canvas')
  const b = (await c.boundingBox())!
  await c.click({ position: { x: b.width / 2, y: b.height / 2 + b.height * 0.27 } })
  await expect(page.locator('.punkte .name').first()).toContainText('Box 1 oben')
  await page.getByRole('button', { name: 'Punkt hier speichern' }).click()
  await page.getByRole('tab', { name: 'Schritte' }).click()
  await page.getByRole('button', { name: 'Pick&Place hinzufügen' }).click()

  // Simulieren
  await page.keyboard.press('4')
  const leiste = page.getByRole('navigation', { name: 'Ablauf' })
  await expect(page.getByLabel('Zeitpunkt in Sekunden')).not.toHaveAttribute('max', '1')
  await expect(page.locator('.ergebnis .gross')).toContainText('Keine Fehler')
  await expect(leiste.getByRole('button', { name: /Simulieren/ })).toContainText('✓')
  await expect(leiste.getByRole('button', { name: /Ausführen/ })).not.toContainText('gesperrt')
  const dauer = Number((await page.getByLabel('Zeitpunkt in Sekunden').getAttribute('max'))!)
  expect(dauer).toBeGreaterThan(5)

  // Schieber in die Mitte: Arm und Werte folgen
  await page.getByLabel('Zeitpunkt in Sekunden').fill(String(dauer / 2))
  await expect(page.locator('.werte h2')).not.toHaveText('Bei 0 s')
  const winkelMitte = await page.locator('.werte .wert').first().textContent()
  // Abspielen mit der Leertaste, dann wieder anhalten
  await page.locator('.werte h2').click()
  await page.keyboard.press('Home')
  await page.keyboard.press(' ')
  await page.waitForTimeout(1500)
  await page.keyboard.press(' ')
  const t = await page.locator('.zeitleiste .zeit strong').textContent()
  expect(Number(t!.replace(',', '.'))).toBeGreaterThan(0.8)
  await page.screenshot({ path: bild('m6_simulieren_ok') })
  expect(winkelMitte).toBeTruthy()

  // Turm in die Bahn stellen → Fehler, Ausführen gesperrt
  await page.keyboard.press('2')
  await page.getByRole('button', { name: 'Box hinzufügen' }).click()
  for (const [f, v] of [['x', '130'], ['y', '-150'], ['L', '60'], ['B', '60'], ['H', '300']] as const) {
    await page.getByLabel(`${f} in mm`).fill(v)
    await page.getByLabel(`${f} in mm`).press('Enter')
  }
  await page.keyboard.press('Escape')
  await page.keyboard.press('Escape')
  await page.keyboard.press('4')
  await expect(page.locator('.ergebnis .gross')).toContainText('Fehler')
  await expect(leiste.getByRole('button', { name: /Simulieren/ })).toContainText('✕')
  await expect(leiste.getByRole('button', { name: /Ausführen/ })).toContainText('gesperrt')
  await expect(page.locator('.meldung.fehler').first()).toContainText('Box 2')
  // Klick auf die Meldung springt zum Zeitpunkt
  await page.locator('.meldung.fehler').first().click()
  await expect(page.locator('.zeitleiste .zeit strong')).not.toHaveText('0')
  await page.screenshot({ path: bild('m6_simulieren_fehler') })

  // Rückgängig entfernt den Turm → wieder frei
  await page.keyboard.press('Control+z')
  await expect(page.locator('.ergebnis .gross')).toContainText('Keine Fehler')
})
