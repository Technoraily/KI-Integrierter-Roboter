/**
 * Zahlen wie im Rest der App: Komma als Dezimalzeichen (30,5), echtes Minus (−), Tausender mit
 * schmalem Abstand (12 400). Bewusst nicht «de-CH» (das schreibt 0.8 und 1’000).
 */
export function zahlText(v: number, stellen = 1, gruppieren = true): string {
  return v
    .toLocaleString('de-DE', { maximumFractionDigits: stellen, useGrouping: gruppieren })
    .replace(/\./g, ' ')
    .replace('-', '−')
}
