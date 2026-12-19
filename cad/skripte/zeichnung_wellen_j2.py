"""Fertigungszeichnungen der zwei Wellen der Säule J2: A3 quer, je ein Blatt, Massstab 2 : 1, Schnitt 5 : 1.

Regeln: ISO 128 (Linien 0,5 / 0,25, Diagonalkreuz für ebene Flächen), ISO 129-1 (Masse), ISO 5456-2 (Methode 1),
ISO 5455 (Massstäbe), ISO 5457 (Blatt), ISO 7200 (Schriftfeld), ISO 3098 (Schrift: cad/fonts/osifont.ttf,
https://github.com/hikikomori82/osifont).

Masse aus saeule_j2.py: Achse J2 y -51 .. 77,2 (128), Fläche 20 links (D-Bohrung Kern-Kassette y -49 .. -35);
Welle Z y -46,2 .. 77,4 (124), Fläche ab 18 bis rechtes Ende (Ritzel-Nabe x 24 .. 32, Z80 x 104 .. 121;
Klemmscheibe x 2 .. 3 und linkes 608 x 4 .. 11 bleiben rund).

Alle Koordinaten in diesem Skript sind mm auf dem Blatt (Ursprung unten links).
"""
import os
import matplotlib
matplotlib.use("Agg")
import numpy as np
import matplotlib.pyplot as plt
from matplotlib import font_manager
from matplotlib.backends.backend_pdf import PdfPages
from matplotlib.patches import Polygon, Circle, PathPatch
from matplotlib.textpath import TextPath
from matplotlib.transforms import Affine2D

HIER = os.path.dirname(os.path.abspath(__file__))
ZIEL = os.path.join(HIER, "..", "..", "docs", "zeichnungen")
FONT = os.path.join(HIER, "..", "fonts", "osifont.ttf")
assert os.path.exists(FONT), "ISO-Schrift fehlt: cad/fonts/osifont.ttf"
FP = font_manager.FontProperties(fname=FONT)
CAP = TextPath((0, 0), "H", size=100, prop=FP).get_extents().height / 100   # Versalhöhe je Schriftgrösse

ZEICHEN = font_manager.get_font(FONT).get_charmap()
matplotlib.rcParams.update({"lines.scale_dashes": False, "pdf.fonttype": 42, "hatch.linewidth": 0.25 * 72 / 25.4})
PT = 72 / 25.4
BREIT, SCHMAL = 0.5, 0.25
STRICHPUNKT = (0, (6 * PT, 0.9 * PT, 0.5 * PT, 0.9 * PT))
M, MQ = 2.0, 5.0                      # Massstab Ansichten, Massstab Schnitt
R, H, FASE = 4.0, 3.5, 0.5            # Radius, Abstand Fläche ab Mitte, Fase (mm am Teil)
SEHNE = float(np.sqrt(R * R - H * H))  # halbe Breite der Fläche


class Blatt:
    def __init__(self, breite=420, hoehe=297):
        self.fig = plt.figure(figsize=(breite / 25.4, hoehe / 25.4))
        ax = self.fig.add_axes([0, 0, 1, 1])
        ax.set_xlim(0, breite)
        ax.set_ylim(0, hoehe)
        ax.axis("off")
        self.ax = ax

    def linie(self, pts, b=SCHMAL, stil="-"):
        x, y = zip(*pts)
        self.ax.plot(x, y, color="black", lw=b * PT, ls=stil, solid_capstyle="round", dash_capstyle="butt", zorder=3)

    def text(self, x, y, s, h=3.5, ha="center", va="baseline", dreh=0, weiss=False):
        """Schrift mit Versalhöhe h; (x, y) = Ankerpunkt, dreh = 90 für von rechts lesbare Masse."""
        if not s:
            return 0
        fehlt = [c for c in s if ord(c) not in ZEICHEN]
        assert not fehlt, ("Zeichen fehlt in der Schrift", fehlt, s)
        p = TextPath((0, 0), s, size=h / CAP, prop=FP)
        e = p.get_extents()
        dx = {"left": -e.x0, "center": -(e.x0 + e.x1) / 2, "right": -e.x1}[ha]
        dy = {"baseline": 0, "center": -h / 2, "top": -h}[va]
        t = Affine2D().translate(dx, dy).rotate_deg(dreh).translate(x, y) + self.ax.transData
        if weiss:
            box = [(e.x0 - 0.6, -0.8), (e.x1 + 0.6, -0.8), (e.x1 + 0.6, h + 0.8), (e.x0 - 0.6, h + 0.8)]
            self.ax.add_patch(Polygon(box, closed=True, fc="white", ec="none", transform=t, zorder=3.5))
        self.ax.add_patch(PathPatch(p, fc="black", ec="none", transform=t, zorder=4))
        return e.width

    def pfeil(self, x, y, richtung, l=3.0):
        """Ausgefüllter Masspfeil, Spitze bei (x, y), zeigt in Richtung (Grad)."""
        a = np.radians(richtung)
        u, n = np.array([np.cos(a), np.sin(a)]), np.array([-np.sin(a), np.cos(a)])
        s = np.array([x, y])
        w = l * np.tan(np.radians(10))
        self.ax.add_patch(Polygon([s, s - l * u + w * n, s - l * u - w * n], closed=True, fc="black", ec="none", zorder=4))

    def mass_h(self, xa, xb, ya, yb, y, s):
        """Waagrechtes Mass; ya / yb = Körperkante, an der die Masshilfslinie beginnt."""
        for x, yk in ((xa, ya), (xb, yb)):
            self.linie([(x, yk), (x, y + (2 if y > yk else -2))])
        self.linie([(xa, y), (xb, y)])
        self.pfeil(xa, y, 180)
        self.pfeil(xb, y, 0)
        self.text((xa + xb) / 2, y + 1.0, s)

    def mass_v(self, ya, yb, xa, xb, x, s, abmass=None):
        """Senkrechtes Mass, von rechts lesbar; abmass = (oben, unten)."""
        for y, xk in ((ya, xa), (yb, xb)):
            self.linie([(xk, y), (x + (2 if x > xk else -2), y)])
        self.linie([(x, ya), (x, yb)])
        self.pfeil(x, ya, 270)
        self.pfeil(x, yb, 90)
        ym = (ya + yb) / 2
        if abmass is None:
            self.text(x - 1.0, ym, s, dreh=90)
        else:
            self.text(x - 1.6, ym - 3.0, s, dreh=90)
            self.text(x - 4.4, ym + 4.0, abmass[0], h=2.5, dreh=90)
            self.text(x - 1.0, ym + 4.0, abmass[1], h=2.5, dreh=90)

    def oberflaeche(self, x, y, s):
        """Oberflächensymbol (materialabtrennend bearbeitet), Spitze auf der Fläche bei (x, y)."""
        h = 5.0
        d = h / np.tan(np.radians(60))
        self.linie([(x - d, y + h), (x, y), (x + 2 * d, y + 2 * h)])
        self.linie([(x - d, y + h), (x + d, y + h)])
        w = TextPath((0, 0), s, size=3.5 / CAP, prop=FP).get_extents().width
        self.linie([(x + 2 * d, y + 2 * h), (x + 2 * d + w + 2, y + 2 * h)])
        self.text(x + 2 * d + 1, y + 2 * h - 4.6, s, ha="left")


def rahmen(b):
    """ISO 5457: A3, Zeichenfläche 390 x 277 (links 20, sonst 10), Feldeinteilung und Zentriermarken."""
    b.linie([(20, 10), (410, 10), (410, 287), (20, 287), (20, 10)], 0.7)
    b.linie([(15, 5), (415, 5), (415, 292), (15, 292), (15, 5)], SCHMAL)
    for (p, q) in (((210, 0), (210, 15)), ((210, 297), (210, 282)), ((0, 148.5), (25, 148.5)), ((420, 148.5), (405, 148.5))):
        b.linie([p, q], 0.7)
    xs = [20] + [x for x in range(60, 410, 50)] + [410]              # 8 Felder
    ys = [10, 48.5, 98.5, 148.5, 198.5, 248.5, 287]                  # 6 Felder
    for x in xs[1:-1]:
        b.linie([(x, 5), (x, 10)])
        b.linie([(x, 287), (x, 292)])
    for y in ys[1:-1]:
        b.linie([(15, y), (20, y)])
        b.linie([(410, y), (415, y)])
    for i, (a, c) in enumerate(zip(xs[:-1], xs[1:])):
        for y in (6.2, 288.2):
            b.text((a + c) / 2 + 3, y, str(i + 1), h=2.5)
    for i, (a, c) in enumerate(zip(ys[:-1], ys[1:])):
        for x in (17.5, 412.5):
            b.text(x, (a + c) / 2 + 3, "FEDCBA"[i], h=2.5)


def rahmen_a4(b):
    """ISO 5457: A4 hoch, Zeichenfläche 180 x 277, Feldeinteilung 4 x 6 und Zentriermarken."""
    b.linie([(20, 10), (200, 10), (200, 287), (20, 287), (20, 10)], 0.7)
    b.linie([(15, 5), (205, 5), (205, 292), (15, 292), (15, 5)], SCHMAL)
    for p, q in (((105, 0), (105, 10)), ((105, 297), (105, 282)), ((0, 148.5), (25, 148.5)), ((210, 148.5), (185, 148.5))):
        b.linie([p, q], 0.7)
    xs = [20, 55, 105, 155, 200]
    ys = [10, 48.5, 98.5, 148.5, 198.5, 248.5, 287]
    for x in xs[1:-1]:
        b.linie([(x, 5), (x, 10)])
        b.linie([(x, 287), (x, 292)])
    for y in ys[1:-1]:
        b.linie([(15, y), (20, y)])
        b.linie([(200, y), (205, y)])
    for i, (a, c) in enumerate(zip(xs[:-1], xs[1:])):
        for y in (6.2, 288.2):
            b.text((a + c) / 2 + 3, y, str(i + 1), h=2.5)
    for i, (a, c) in enumerate(zip(ys[:-1], ys[1:])):
        for x in (17.5, 202.5):
            b.text(x, (a + c) / 2 + 3, "FEDCBA"[i], h=2.5)


def projektionssymbol(b, x, y):
    """Projektionsmethode 1: Kegelstumpf (kleines Ende links), Kreise rechts."""
    b.linie([(x, y - 2), (x + 9, y - 4), (x + 9, y + 4), (x, y + 2), (x, y - 2)], BREIT)
    b.linie([(x - 2, y), (x + 11, y)], SCHMAL, STRICHPUNKT)
    cx = x + 18
    for r in (2, 4):
        b.ax.add_patch(Circle((cx, y), r, fc="none", ec="black", lw=BREIT * PT, zorder=3))
    b.linie([(cx - 6, y), (cx + 6, y)], SCHMAL, STRICHPUNKT)
    b.linie([(cx, y - 6), (cx, y + 6)], SCHMAL, STRICHPUNKT)


def feld(b, x0, y0, x1, y1, titel, wert, h=3.5):
    b.linie([(x0, y0), (x1, y0), (x1, y1), (x0, y1), (x0, y0)], SCHMAL)
    b.text(x0 + 1.2, y1 - 3.0, titel, h=1.8, ha="left")
    b.text(x0 + 2.0, y0 + 2.2, wert, h=h, ha="left")


def schriftfeld(b, titel, nummer, blatt, masse, x=230, massstab="2 : 1", wo="Säule J2, Stückzahl 1"):
    """ISO 7200, 180 mm breit, unten rechts."""
    re = x + 180
    # Zusatzfelder
    feld(b, x, 46, x + 85, 58, "Werkstoff / Rohteil", "Stahl, Präzisionswelle Ø 8, beigestellt")
    feld(b, x + 85, 46, x + 108, 58, "Massstab", massstab, 5)
    feld(b, x + 108, 46, x + 134, 58, "Masse", masse)
    b.linie([(x + 134, 46), (re, 46), (re, 58), (x + 134, 58), (x + 134, 46)])
    projektionssymbol(b, x + 143, 52)
    feld(b, x, 34, x + 55, 46, "Verantwortliche Stelle", "Projekt Roboterarm")
    feld(b, x + 55, 34, x + 100, 46, "Erstellt durch", "Claude (KI)")
    feld(b, x + 100, 34, x + 145, 46, "Genehmigt durch", "")
    feld(b, x + 145, 34, re, 46, "Sprache", "de")
    feld(b, x, 22, x + 55, 34, "Dokumentenart", "Fertigungszeichnung")
    feld(b, x + 55, 10, x + 135, 34, "Titel, Zusatztitel", "")
    b.text(x + 58, 21, titel, h=7, ha="left")
    b.text(x + 58, 13.5, wo, h=3.5, ha="left")
    feld(b, x + 135, 22, re, 34, "Zeichnungsnummer", nummer, 5)
    feld(b, x, 10, x + 55, 22, "Dokumentenstatus", "zur Fertigung")
    feld(b, x + 135, 10, x + 147, 22, "Änd.", "A")
    feld(b, x + 147, 10, x + 169, 22, "Ausgabedatum", "2026-12-19", 2.5)
    feld(b, x + 169, 10, re, 22, "Blatt", blatt, 2.5)
    b.linie([(x, 10), (re, 10), (re, 58), (x, 58), (x, 10)], 0.7)
    # allgemeine Angaben über dem Schriftfeld
    for y, s in ((84, "Tolerierung ISO 8015"), (77.5, "Allgemeintoleranzen ISO 2768-m"),
                 (71, "Bearbeitete Flächen: Ra 3,2"), (63, "Werkstückkanten ISO 13715")):
        b.text(x + 2, y, s, ha="left")
    b.linie([(x + 59, 61), (x + 66, 68)])                                   # Hinweislinie mit Winkelsymbol
    b.linie([(x + 66, 73), (x + 66, 68), (x + 81, 68)], BREIT)
    b.text(x + 67.5, 69.5, "-0,3", ha="left")


def hauptansicht(b, L, f0, f1, x0, yc):
    """Vorderansicht: Fläche oben, als Kante sichtbar."""
    X = lambda x: x0 + x * M
    r, h, c = R * M, H * M, FASE * M
    ol = yc + (h if f0 == 0 else r)
    orr = yc + (h if f1 == L else r)
    p = [(X(0), yc - r + c), (X(0), min(ol, yc + h))]
    if f0 == 0:
        pass
    else:
        p = [(X(0), yc - r + c), (X(0), yc + r - c), (X(FASE), yc + r), (X(f0), yc + r), (X(f0), yc + h)]
    if f1 == L:
        p += [(X(L), yc + h)]
    else:
        p += [(X(f1), yc + h), (X(f1), yc + r), (X(L - FASE), yc + r), (X(L), yc + r - c)]
    p += [(X(L), yc - r + c), (X(L - FASE), yc - r), (X(FASE), yc - r)]
    b.linie(p + [p[0]], BREIT)
    for x, oben in ((FASE, ol), (L - FASE, orr)):                   # Fasenkanten
        b.linie([(X(x), yc - r), (X(x), oben)], BREIT)
    b.linie([(X(0) - 4, yc), (X(L) + 4, yc)], SCHMAL, STRICHPUNKT)
    return ol, orr


def draufsicht(b, L, f0, f1, x0, yc):
    """Ansicht von oben (Methode 1: unter der Vorderansicht), Blick auf die Fläche mit Diagonalkreuz."""
    X = lambda x: x0 + x * M
    r, c, s = R * M, FASE * M, SEHNE * M
    u = [(X(0), yc - r + c), (X(0), yc + r - c), (X(FASE), yc + r), (X(L - FASE), yc + r), (X(L), yc + r - c),
         (X(L), yc - r + c), (X(L - FASE), yc - r), (X(FASE), yc - r)]
    b.linie(u + [u[0]], BREIT)
    for x, auf_flaeche in ((FASE, f0 == 0), (L - FASE, f1 == L)):
        if auf_flaeche:                                              # die Fläche unterbricht die Fasenkante
            b.linie([(X(x), yc - r), (X(x), yc - s)], BREIT)
            b.linie([(X(x), yc + s), (X(x), yc + r)], BREIT)
        else:
            b.linie([(X(x), yc - r), (X(x), yc + r)], BREIT)

    def fasenkurve(links):
        """Schnittlinie Fläche / Fasenkegel (Hyperbel) am Wellenende."""
        t = np.linspace(-SEHNE, SEHNE, 41)
        x = np.sqrt(t ** 2 + H ** 2) - H
        return [(X(xx if links else L - xx), yc + tt * M) for xx, tt in zip(x, t)]

    a = X(f0 if f0 > 0 else FASE)
    e = X(f1 if f1 < L else L - FASE)
    for sgn in (1, -1):
        b.linie([(a, yc + sgn * s), (e, yc + sgn * s)], BREIT)
    for x, offen, links in ((a, f0 > 0, True), (e, f1 < L, False)):
        if offen:
            b.linie([(x, yc - s), (x, yc + s)], BREIT)               # Ende der Fläche
        else:
            b.linie(fasenkurve(links), BREIT)
    b.linie([(a, yc - s), (e, yc + s)])                              # Diagonalkreuz = ebene Fläche
    b.linie([(a, yc + s), (e, yc - s)])
    b.linie([(X(0) - 4, yc), (X(L) + 4, yc)], SCHMAL, STRICHPUNKT)


def schnittverlauf(b, x, yc):
    """Schnittebene A-A, Blick nach links."""
    r = R * M
    for sgn in (1, -1):
        b.linie([(x, yc + sgn * (r + 2)), (x, yc + sgn * (r + 9))], 0.7)
        y = yc + sgn * (r + 7)
        b.linie([(x, y), (x + 8, y)])
        b.pfeil(x + 0.4, y, 180, 4.0)
        b.text(x + 10, y - 2.5, "A", h=5)
    b.linie([(x, yc - r - 2), (x, yc + r + 2)], SCHMAL, STRICHPUNKT)


def schnitt(b, cx, cy):
    r, h = R * MQ, H * MQ
    a = np.arcsin(H / R)
    t = np.linspace(np.pi - a, 2 * np.pi + a, 300)
    b.ax.add_patch(Polygon(np.c_[cx + r * np.cos(t), cy + r * np.sin(t)], closed=True, fc="white", ec="black",
                           lw=BREIT * PT, hatch="///", zorder=2))
    b.linie([(cx - r - 4, cy), (cx + r + 4, cy)], SCHMAL, STRICHPUNKT)
    b.linie([(cx, cy - r - 4), (cx, cy + r + 4)], SCHMAL, STRICHPUNKT)
    w = r * np.cos(a)
    b.mass_v(cy - r, cy + h, cx, cx - w, cx - r - 12, "7,5", ("0", "-0,1"))
    b.linie([(cx + w, cy + h), (cx + r + 12, cy + h)])              # Bezugslinie für das Oberflächensymbol
    b.oberflaeche(cx + r + 4, cy + h, "Ra 3,2")
    b.text(cx, cy + r + 9, "A-A (5 : 1)", h=5)


def fasenangabe(b, x0, L, yc, dx=9):
    """Hinweislinie an die rechte Fase."""
    x, y = x0 + (L - FASE / 2) * M, yc - (R - FASE / 2) * M
    ende = x + dx + (29 if dx > 0 else -29)                  # Fahne zeigt vom Teil weg
    b.linie([(x, y), (x + dx, y - 14), (ende, y - 14)])
    b.pfeil(x, y, np.degrees(np.arctan2(14, -dx)), 3.0)
    b.text(min(x + dx, ende) + 1, y - 13, "2× 0,5 × 45°", ha="left")


def zeichnung(titel, nummer, blatt, masse, L, f0, f1, anmerkungen, a4=False):
    """A3 quer im Massstab 2 : 1, mit a4=True A4 hoch im Massstab 1 : 1 (Drucker ohne A3)."""
    global M
    alt, M = M, 1.0 if a4 else 2.0
    b = Blatt(210, 297) if a4 else Blatt()
    (rahmen_a4 if a4 else rahmen)(b)
    x0 = (20 + (200 if a4 else 410)) / 2 - L * M / 2 - 8
    yc, yd = (240.0, 200.0) if a4 else (222.0, 165.0)
    r, h = R * M, H * M
    ol, orr = hauptansicht(b, L, f0, f1, x0, yc)
    draufsicht(b, L, f0, f1, x0, yd)
    X = lambda x: x0 + x * M

    if f0 == 0:
        b.mass_h(X(0), X(f1), ol, yc + r, yc + 22, "%d ±0,5" % f1)
        schnittverlauf(b, X(f1 / 2), yc)
    else:
        b.mass_h(X(0), X(f0), yc + r - FASE * M, yc + r, yc + 22, "%d ±1" % f0)
        schnittverlauf(b, X(72), yc)
    b.mass_h(X(0), X(L), ol if f0 == 0 else yc + r - FASE * M, orr if f1 == L else yc + r - FASE * M, yc + 32, "%d ±0,2" % L)
    # Durchmesser als Hilfsmass (Rohteil, wird nicht bearbeitet)
    b.mass_v(yd - r, yd + r, X(L - FASE), X(L - FASE), X(L) + 14, "(Ø 8)")
    fasenangabe(b, x0, L, yc, -12 if a4 else 9)

    schnitt(b, *((75, 156) if a4 else (80, 100)))
    y, xa = (125, 25) if a4 else (58, 30)
    b.text(xa, y, "Anmerkungen:", h=5, ha="left")
    for i, s in enumerate(anmerkungen):
        b.text(xa + 6 if s.startswith(" ") else xa, y - 7 - 5.5 * i, s.strip(), ha="left")
    schriftfeld(b, titel, nummer, blatt, masse, *((20, "1 : 1") if a4 else (230, "2 : 1")))
    M = alt
    return b


ALLE = ["Mantelfläche Ø 8 ist Lagersitz: nicht nacharbeiten, keine Spannspuren.",
        "Härte vor der Bearbeitung prüfen. Gehärtet: trennschleifen und Fläche",
        "schleifen, gekühlt (keine Anlauffarben)."]

BLAETTER = [
    ("Welle_1_J2_Achse", dict(titel="J2-Achse", nummer="RA-J2-001", blatt="1/1", masse="0,05 kg", L=128, f0=0, f1=20,
                             anmerkungen=["1.  " + ALLE[0], "2.  " + ALLE[1], "     " + ALLE[2],
                                          "3.  Auslauf der Schleifscheibe zulässig; Ende höchstens",
                                          "     28 mm ab linker Stirnfläche."])),
    ("Welle_2_Welle_Z", dict(titel="Welle Z", nummer="RA-J2-002", blatt="1/1", masse="0,05 kg", L=124, f0=18, f1=124,
                             anmerkungen=["1.  " + ALLE[0], "2.  " + ALLE[1], "     " + ALLE[2],
                                          "3.  Auslauf der Schleifscheibe zulässig; er darf frühestens",
                                          "     13 mm ab linker Stirnfläche beginnen."])),
]

def pruefblatt():
    """A4 quer, beide Wellen 1 : 1 zum Auflegen; Marken liegen neben dem Teil, damit sie sichtbar bleiben."""
    global M
    alt, M = M, 1.0
    b = Blatt(297, 210)
    b.text(20, 192, "Prüfschablone 1 : 1 - Wellen Säule J2", h=6, ha="left")
    b.text(20, 183, "A4 quer, mit 100 % (tatsächliche Grösse) drucken. Welle mit dem LINKEN Ende an die Linie 0 legen.", ha="left")
    x0 = 85.0
    for name, L, f0, f1, yc in (("J2-Achse", 128, 0, 20, 150.0), ("Welle Z", 124, 18, 124, 92.0)):
        yd = yc - 18
        hauptansicht(b, L, f0, f1, x0, yc)
        draufsicht(b, L, f0, f1, x0, yd)
        b.text(20, yc - 2, name, h=5, ha="left")
        b.text(x0 - 9, yc - 1.5, "Seite", h=2.5, ha="right")
        b.text(x0 - 9, yd - 1.5, "Fläche oben", h=2.5, ha="right")
        for x in sorted({0, f0, f1, L}):
            b.linie([(x0 + x, yc + 6), (x0 + x, yc + 14)])
            b.linie([(x0 + x, yd - 6), (x0 + x, yd - 12)])
            b.text(x0 + x, yc + 15.5, str(x), h=3.5)
    # Kontrollmassstab
    y = 36.0
    b.linie([(x0, y), (x0 + 100, y)], BREIT)
    for i in range(101):
        b.linie([(x0 + i, y), (x0 + i, y + (5 if i % 10 == 0 else 3.5 if i % 5 == 0 else 2))])
        if i % 10 == 0:
            b.text(x0 + i, y + 6.5, str(i), h=2.5)
    b.text(x0, y - 7, "Zuerst prüfen: Diese Strecke muss mit dem Lineal genau 100 mm messen.", ha="left")
    b.text(x0, y - 14, "Nur zur groben Kontrolle. Das Restmass 7,5 mm mit dem Messschieber messen.", ha="left")
    M = alt
    return b


os.makedirs(ZIEL, exist_ok=True)
b = pruefblatt()
b.fig.savefig(os.path.join(ZIEL, "Wellen_J2_Pruefblatt_1zu1.pdf"))
b.fig.savefig(os.path.join(ZIEL, "Wellen_J2_Pruefblatt_1zu1.png"), dpi=130)
plt.close(b.fig)
try:
    with PdfPages(os.path.join(ZIEL, "Wellen_J2.pdf")) as pdf:
        for datei, angaben in BLAETTER:
            b = zeichnung(**angaben)
            pdf.savefig(b.fig)
            b.fig.savefig(os.path.join(ZIEL, datei + ".png"), dpi=130)
            plt.close(b.fig)
except PermissionError:
    print("WARNUNG: Wellen_J2.pdf ist geöffnet und wurde NICHT neu geschrieben")
with PdfPages(os.path.join(ZIEL, "Wellen_J2_A4.pdf")) as pdf:
    for datei, angaben in BLAETTER:
        b = zeichnung(a4=True, **angaben)
        pdf.savefig(b.fig)
        b.fig.savefig(os.path.join(ZIEL, datei + "_A4.png"), dpi=130)
        plt.close(b.fig)
print("OK", os.path.abspath(ZIEL))
