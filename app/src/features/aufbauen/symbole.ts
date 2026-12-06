// Eigene Symbole für den Schritt «Aufbauen» (Raster 20 px, Strich 1,5 px, nur Grundformen; Gestaltung 8.3).
export const SYMBOL: Record<string, string> = {
  box: 'M4 7 L10 4 L16 7 L16 14 L10 17 L4 14 Z M4 7 L10 10 L16 7 M10 10 V17',
  zylinder: 'M4 6 A6 2.5 0 0 0 16 6 A6 2.5 0 0 0 4 6 M4 6 V14 A6 2.5 0 0 0 16 14 V6',
  tisch: 'M2 7 H18 V9 H2 Z M4 9 V16 M16 9 V16',
  modell: 'M10 2 V10 M7 7 L10 10 L13 7 M3 11 L10 14.5 L17 11 M3 11 V15 L10 18.5 L17 15 V11',
  zone: 'M4 4 H16 V16 H4 Z M4 9 L9 4 M4 14 L14 4 M7 16 L16 7 M12 16 L16 12',
  verschieben: 'M10 2 V18 M2 10 H18 M10 2 L7.5 4.5 M10 2 L12.5 4.5 M10 18 L7.5 15.5 M10 18 L12.5 15.5 M2 10 L4.5 7.5 M2 10 L4.5 12.5 M18 10 L15.5 7.5 M18 10 L15.5 12.5',
  drehen: 'M16 10 A6 6 0 1 1 13 4.8 M13 4.8 L13.4 1.8 M13 4.8 L10 5.6 M10 10 V10.01',
  tischlegen: 'M6 3 H14 V9 H6 Z M10 10 V14 M8 12 L10 14 L12 12 M2 16 H18',
  duplizieren: 'M7 7 H16 V16 H7 Z M4 13 V4 H13',
  loeschen: 'M5 5 L15 15 M15 5 L5 15',
}
