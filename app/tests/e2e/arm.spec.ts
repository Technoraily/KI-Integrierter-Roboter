import { expect, gehe, test } from './fixture'

// Achstest J1 gegen den simulierten Arduino im Rust-Kern (echte Zeit, darum die langen Fristen)
const bild = (n: string) => `${process.env.BILDER ?? 'test-results'}/${n}.png`
const zahl = (s: string) => Number(s.replace('−', '-').replace(',', '.').replace(/[^\d.-]/g, ''))

test('J1 verbinden, halten, referenzieren, prüfen, Not-Halt', async ({ page }) => {
  test.setTimeout(180_000)
  await gehe(page, '/?q=0,30,60,0,60,0')
  await page.waitForTimeout(1500)
  await page.screenshot({ path: bild('arm_getrennt') })
  await page.getByLabel('Anschluss').selectOption('simulation')
  await page.getByRole('button', { name: 'Verbinden', exact: true }).click()
  const winkel = page.getByTestId('j1-winkel')
  const lies = async () => zahl(await winkel.innerText())
  await expect(winkel).toHaveText('0,0°', { timeout: 10_000 })

  // Ein Schritt
  await page.getByRole('button', { name: 'Arm J1 plus' }).click()
  await expect(winkel).toHaveText('1,0°')

  // Halten zum Fahren, Loslassen hält
  await page.getByRole('radio', { name: 'halten' }).click()
  await page.getByRole('button', { name: 'Arm J1 plus' }).hover()
  await page.mouse.down()
  await page.waitForTimeout(1500)
  await page.mouse.up()
  await expect(page.getByText('steht', { exact: true })).toBeVisible()
  const a = await lies()
  expect(a).toBeGreaterThan(3.5) // 1,0° + 1,5 s × 3 °/s, mit Rampe
  expect(a).toBeLessThan(7)
  await page.waitForTimeout(400)
  expect(await lies()).toBe(a)

  // Referenzfahrt mit Rückfrage
  await page.getByRole('button', { name: 'Referenzfahrt', exact: true }).click()
  await page.screenshot({ path: bild('arm_referenz_frage') })
  await page.getByRole('button', { name: 'Stimmt, starten' }).click()
  await expect(page.getByRole('status').getByText('J1 ist referenziert')).toBeVisible({ timeout: 60_000 })
  await expect(winkel).toHaveText(/^−?0,0°$/)

  // Schrittprüfung
  await page.getByRole('radio', { name: '12 °/s' }).click()
  await page.getByLabel('± in °').fill('15')
  await page.getByLabel('± in °').press('Enter')
  await page.getByLabel('Runden in mal').fill('1')
  await page.getByLabel('Runden in mal').press('Enter')
  await page.getByRole('button', { name: 'Starten', exact: true }).click()
  await expect(page.getByTestId('pruefung')).toContainText('Keine Schritte verloren', { timeout: 40_000 })
  await page.screenshot({ path: bild('arm_geprueft') })

  // Leertaste während der Fahrt = Not-Halt
  await page.getByLabel('Ziel in °').fill('100')
  await page.getByLabel('Ziel in °').press('Enter')
  await page.getByRole('button', { name: 'Hinfahren' }).click()
  await expect.poll(lies).toBeGreaterThan(20)
  await page.keyboard.press(' ')
  await expect(page.getByRole('status').getByText('Not-Halt: J1 steht')).toBeVisible()
  await page.screenshot({ path: bild('arm_nothalt') })
  await page.getByRole('button', { name: 'Quittieren' }).click()
  await expect(page.getByText(/nicht referenziert/)).toBeVisible()

  // Ohne Referenz nur zur Mitte: J1 steht auf der Plus-Seite
  await page.getByLabel('Ziel in °').fill('5')
  await page.getByLabel('Ziel in °').press('Enter')
  await page.getByRole('button', { name: 'Hinfahren' }).click()
  await expect(page.getByRole('status').getByText('In dieser Richtung liegt der Anschlag')).toBeVisible()
  expect(await lies()).toBe(0)
  await page.screenshot({ path: bild('arm_schutz') })

  // Anschlagschutz aus: dieselbe Fahrt geht jetzt
  const schutz = page.getByRole('radiogroup', { name: 'Anschlagschutz' })
  await schutz.getByRole('radio', { name: 'aus' }).click()
  await expect(page.getByText('Schutz aus: J1 fährt bis in den Anschlag')).toBeVisible()
  await page.getByRole('button', { name: 'Hinfahren' }).click()
  await expect(winkel).toHaveText('5,0°', { timeout: 10_000 })
  await page.screenshot({ path: bild('arm_schutz_aus') })
  await schutz.getByRole('radio', { name: 'an', exact: true }).click()
  await expect(page.getByText('Schutz aus: J1 fährt bis in den Anschlag')).toBeHidden()

  // Schritt wechseln hält den Arm an
  await page.getByLabel('Ziel in °').fill('-10')
  await page.getByLabel('Ziel in °').press('Enter')
  await page.getByRole('button', { name: 'Hinfahren' }).click()
  await page.waitForTimeout(700)
  await page.getByRole('navigation', { name: 'Ablauf' }).getByRole('button', { name: /Aufbauen/ }).click()
  await page.waitForTimeout(700)
  await page.getByRole('navigation', { name: 'Ablauf' }).getByRole('button', { name: /Einrichten/ }).click()
  await expect(page.getByText('steht', { exact: true })).toBeVisible()
  expect(await lies()).toBeLessThan(5)
  expect(await lies()).toBeGreaterThan(-6)

  await page.getByRole('button', { name: 'Trennen' }).click()
  await expect(page.getByRole('button', { name: 'Verbinden', exact: true })).toBeVisible()
})
