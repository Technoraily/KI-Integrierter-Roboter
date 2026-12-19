"""Fertigungszeichnung der festen J3-Achse (Oberarm): runde Welle Ø 8 x 133, nur ablängen und fasen.

Blatt, Schriftfeld und Masse-Werkzeuge aus zeichnung_wellen_j2.py. Länge aus den CAD-Skripten (y quer):
linke Stirnfläche = Nabe Platte L y -55 (oberarm_j3.py, y_a + 12), Klemmscheibe aussen y 76,1 (saeule_j2.py),
Mindestlänge 131,1; mit 133 steht die Welle 1,9 mm hinter der Klemmscheibe vor. Keine Fläche: der Kern J3 hat eine
runde Bohrung, der Gewindestift in der Nabe drückt auf den Mantel.
Die zweite Welle im Oberarm (Welle Z3) ist eine Kopie der Welle Z: Zeichnung RA-J2-002.
"""
import os

_hier = os.path.dirname(os.path.abspath(__file__))
_q = open(os.path.join(_hier, "zeichnung_wellen_j2.py"), encoding="utf-8").read()
exec(_q[:_q.index("os.makedirs(ZIEL")])

L3 = 133


def zeichnung_j3(a4=False):
    global M
    alt, M = M, 1.0 if a4 else 2.0
    b = Blatt(210, 297) if a4 else Blatt()
    (rahmen_a4 if a4 else rahmen)(b)
    x0 = (20 + (200 if a4 else 410)) / 2 - L3 * M / 2 - 8
    yc = 230.0 if a4 else 200.0
    r = R * M
    X = lambda x: x0 + x * M
    c = FASE * M                                        # runde Welle, beide Enden gefast
    b.linie([(X(0), yc - r + c), (X(0), yc + r - c), (X(FASE), yc + r), (X(L3 - FASE), yc + r), (X(L3), yc + r - c),
             (X(L3), yc - r + c), (X(L3 - FASE), yc - r), (X(FASE), yc - r), (X(0), yc - r + c)], BREIT)
    for x in (FASE, L3 - FASE):
        b.linie([(X(x), yc - r), (X(x), yc + r)], BREIT)
    b.linie([(X(0) - 4, yc), (X(L3) + 4, yc)], SCHMAL, STRICHPUNKT)
    b.mass_h(X(0), X(L3), yc + r - FASE * M, yc + r - FASE * M, yc + 24, "%d ±0,2" % L3)
    b.mass_v(yc - r, yc + r, X(L3 - FASE), X(L3 - FASE), X(L3) + 14, "" if a4 else "(Ø 8)")
    if a4:                                              # Mass zu kurz für die Zahl: darüber setzen
        b.linie([(X(L3) + 14, yc + r), (X(L3) + 14, yc + r + 14)])
        b.text(X(L3) + 13, yc + r + 8, "(Ø 8)", dreh=90)
    fasenangabe(b, x0, L3, yc, -12 if a4 else 9)
    y, xa = (170, 25) if a4 else (130, 30)
    b.text(xa, y, "Anmerkungen:", h=5, ha="left")
    for i, s in enumerate(["1.  " + ALLE[0],
                           "2.  Nur ablängen und beide Enden fasen; keine Fläche.",
                           "3.  Härte vor der Bearbeitung prüfen. Gehärtet: trennschleifen,",
                           "     gekühlt (keine Anlauffarben)."]):
        b.text(xa + 6 if s.startswith(" ") else xa, y - 7 - 5.5 * i, s.strip(), ha="left")
    schriftfeld(b, "J3-Achse", "RA-J3-001", "1/1", "0,05 kg", *((20, "1 : 1") if a4 else (230, "2 : 1")),
                wo="Oberarm J3, Stückzahl 1")
    M = alt
    return b


os.makedirs(ZIEL, exist_ok=True)
for endung, a4 in (("", False), ("_A4", True)):
    b = zeichnung_j3(a4)
    b.fig.savefig(os.path.join(ZIEL, "Welle_J3_Achse" + endung + ".pdf"))
    b.fig.savefig(os.path.join(ZIEL, "Welle_J3_Achse" + endung + ".png"), dpi=130)
    plt.close(b.fig)
print("OK", os.path.abspath(ZIEL))
