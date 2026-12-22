// Alle Texte der Oberfläche. Englisch folgt nach v0.1 als en.ts mit denselben Schlüsseln.
export const de = {
  app: 'Roboter-Studio',
  schritte: ['Einrichten', 'Aufbauen', 'Programmieren', 'Simulieren', 'Ausführen'],
  gelenke: 'Gelenke',
  nullstellung: 'Nullstellung',
  arbeitsstellung: 'Arbeitsstellung',
  webgl2Fehlt:
    'Die 3D-Ansicht braucht WebGL2, und dieser Browser bzw. diese Grafikkarte bietet es nicht an. Grafiktreiber aktualisieren oder einen anderen Browser versuchen.',
  ansicht: { iso: 'Schräg', vorn: 'Vorn', seite: 'Seite', oben: 'Oben' },
  jog: {
    titel: 'Bewegen',
    modus: 'Art der Bewegung',
    gelenke: 'Gelenke',
    kartesisch: 'Gerade (x y z)',
    schritt: 'Schritt',
    bezug: 'Bezug',
    basis: 'Basis',
    werkzeug: 'Werkzeug',
    tempo: 'Tempo',
  },
} as const

export const t = de
