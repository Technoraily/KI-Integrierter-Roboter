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
    tastatur: 'Tastatur: Pfeile = x/y, Bild↑/↓ = z. Halten zum Fahren, Loslassen = Halt.',
  },
  griff: 'In 3D an den Pfeilen am Flansch ziehen (rot = x, grün = y, blau = z): der Arm folgt mit begrenztem Tempo.',
  vorschauHinweis2: 'Nur Simulation. Kollision und Programme folgen in M4 bis M6.',
} as const

export const t = de
