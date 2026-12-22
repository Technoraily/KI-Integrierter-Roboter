import { expect, gehe, test } from './fixture'

// Ausführen (M7) gegen den simulierten Arduino: J1 fährt das Programm, J2 bis J6 laufen im Bild mit
const bild = (n: string) => `${process.env.BILDER ?? 'test-results'}/${n}.png`
const zahl = (s: string) => Number(s.replace('−', '-').replace(',', '.').replace(/[^\d.-]/g, ''))

test('Ausführen: Sperren, Start mit Rückfrage, Pause, Weiter, Nachmessen, Schrittwechsel, Not-Halt', async ({ page }) => {
  test.setTimeout(180_000)
  page.setDefaultTimeout(10_000)
  await page.evaluate(() => localStorage.setItem('erste-aufgabe', 'da'))
  await gehe(page, '/?q=0,30,60,0,60,0')
  await page.waitForTimeout(2000)
  const panel = page.getByRole('region', { name: 'Programm ausführen' })

  // Programm: von der Mitte nach links und zurück
  await page.keyboard.press('3')
  const punkt = async () => {
    await page.getByRole('tab', { name: /Punkte/ }).click()
    await page.getByRole('button', { name: 'Punkt hier speichern' }).click()
  }
  await punkt()
  await page.getByRole('button', { name: 'J1 plus' }).hover()
  await page.mouse.down()
  await page.waitForTimeout(2500)
  await page.mouse.up()
  await page.waitForTimeout(800)
  await punkt()
  await page.getByRole('tab', { name: 'Schritte' }).click()
  for (const n of ['Punkt 1', 'Punkt 2', 'Punkt 1']) {
    await page.getByRole('button', { name: 'Fahren hinzufügen' }).click()
    await page.locator('.eigenschaften select').first().selectOption({ label: n })
  }

  // Ohne Arm kein Start
  await page.keyboard.press('Escape')
  await page.keyboard.press('5')
  await expect(panel).toContainText('Kein Arm verbunden')
  await page.keyboard.press('1')
  await page.getByLabel('Anschluss').selectOption('simulation')
  await page.getByRole('button', { name: 'Verbinden', exact: true }).click()
  await expect(page.getByTestId('j1-winkel')).toHaveText('0,0°', { timeout: 10_000 })
  await page.keyboard.press('5')
  await expect(panel).toContainText('noch nicht referenziert')
  await page.keyboard.press('1')
  await page.getByRole('button', { name: 'Referenzfahrt', exact: true }).click()
  await page.getByRole('button', { name: 'Stimmt, starten' }).click()
  await expect(page.getByRole('status').getByText('J1 ist referenziert')).toBeVisible({ timeout: 60_000 })

  // Simulieren gibt frei, dann starten
  await page.keyboard.press('4')
  await expect(page.locator('.ergebnis .gross')).toContainText('Keine Fehler')
  await page.keyboard.press('5')
  await page.screenshot({ path: bild('ausfuehren_bereit') })
  const starten = async () => {
    await panel.getByRole('button', { name: 'Start', exact: true }).click()
    await expect(panel).toContainText('fährt jetzt von selbst')
    await panel.getByRole('button', { name: 'Ja, starten' }).click()
  }
  const phase = page.getByTestId('lauf-phase')
  await starten()
  await expect(phase).toHaveText('läuft', { timeout: 20_000 })
  await page.waitForTimeout(1500)
  await page.screenshot({ path: bild('ausfuehren_laeuft') })
  await panel.getByRole('button', { name: 'Pause' }).click()
  await expect(phase).toHaveText('Pause')
  const zeit = async () => Number(await panel.getByRole('progressbar').getAttribute('value'))
  const z = await zeit()
  await page.waitForTimeout(700)
  expect(await zeit()).toBe(z)
  await page.screenshot({ path: bild('ausfuehren_pause') })
  await panel.getByRole('button', { name: 'Weiter' }).click()
  await expect(page.getByTestId('lauf-ergebnis')).toContainText('Fertig, keine Schritte verloren', { timeout: 60_000 })
  expect(zahl((await page.getByTestId('lauf-ergebnis').innerText()).match(/höchstens ([\d,]+)°/)![1])).toBeLessThan(3)
  await page.screenshot({ path: bild('ausfuehren_fertig') })
  await expect(page.getByRole('region', { name: 'Erste Aufgabe' }).getByRole('listitem').filter({ hasText: 'Ausführen, simuliert' })).toContainText('erledigt')

  // Schrittwechsel macht Pause, Abbrechen beendet
  await starten()
  await expect(phase).toHaveText('läuft', { timeout: 20_000 })
  await page.keyboard.press('4')
  await page.waitForTimeout(800)
  await page.keyboard.press('5')
  await expect(phase).toHaveText('Pause')
  await panel.getByRole('button', { name: 'Abbrechen' }).click()
  await expect(page.getByTestId('lauf-ergebnis')).toContainText('Abgebrochen')

  // Leertaste = Not-Halt
  await starten()
  await expect(phase).toHaveText('läuft', { timeout: 20_000 })
  await page.waitForTimeout(800)
  await page.keyboard.press(' ')
  await expect(page.getByRole('status').getByText('Not-Halt: J1 steht')).toBeVisible()
  await expect(page.getByTestId('lauf-ergebnis')).toContainText('Abgebrochen')
})
