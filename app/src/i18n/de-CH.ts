// Alle Texte der Oberfläche. Englisch folgt nach v0.1 als en.ts mit denselben Schlüsseln.
export const de = {
  app: 'Roboter-Studio',
  schritte: ['Einrichten', 'Aufbauen', 'Programmieren', 'Simulieren', 'Ausführen'],
  modusSim: 'Nur Simulation',
  gelenke: 'Gelenke',
  nullstellung: 'Nullstellung',
  arbeitsstellung: 'Arbeitsstellung',
  flansch: 'Flansch (TCP ohne Werkzeug)',
  vorschauHinweis:
    'Vorschau: Gelenke von Hand stellen. Kinematik-Prüfung, Kollision und Programme folgen in M1 bis M6.',
  kommtIn: (m: string) => `Dieser Schritt wird in ${m} gebaut.`,
  webgl2Fehlt:
    'Die 3D-Ansicht braucht WebGL2, und dieser Browser bzw. diese Grafikkarte bietet es nicht an. Grafiktreiber aktualisieren oder einen anderen Browser versuchen.',
  ansicht: { iso: 'Schräg', vorn: 'Vorn', seite: 'Seite', oben: 'Oben' },
} as const

export const t = de
