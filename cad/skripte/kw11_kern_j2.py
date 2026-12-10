"""Gemeinsame Masse und Werkzeuge: Kabelkern (Uhrfeder) und Endschalter KW11 an J2 und J3 (Stand 10.12.2026).

Geladen von saeule_j2.py (Säulenplatte L: Schlitz, Einsätze, Fenster, Schalterwand J2) und oberarm_j3.py (Kern,
Nocke, Schalter J3). Braucht: math, tbm, prisma_xz, zyl_y, Y_PLATTE, T_PLATTE (aus saeule_j2_bauraum.py).
"""
import math

YP, TP = Y_PLATTE, T_PLATTE
UNION = adsk.fusion.BooleanTypes.UnionBooleanType
DIFF = adsk.fusion.BooleanTypes.DifferenceBooleanType

W_KERN_J2 = dict(schrauben=(45.0, 115.0, 295.0), tasche=205.0, kassette=True)   # Tasche zeigt zum Kabelkanal der Wange
# Gutachten Oberarm R1 K1 / R2 (10.12.): Kern J2 als Einsteck-Kassette VON AUSSEN (wie die Wickelfeder im Lenkrad):
# Säulenplatte L mit Loch Ø 32,5; der Kern geht nach dem Oberarm-Paket durch das Loch in die Dose, Litzen seitlich in
# die offene Tasche gelegt. Flansch aussen (C-Form, frei beim Bündel 165..245°), 3 x M3 x 12 bei r 24 in Einsätze der
# Platte (von aussen). Die Achse J2 hat eine gefeilte Fläche (0,5 tief), der Kern eine D-Bohrung (ersetzt Nabe L und
# Gewindestift); aussen hält eine Klemmscheibe die Achse. Flansch vorn bei x +25,5 flach (Wangenschale L, Gutachten R3).
KASSETTE = dict(r_loch=16.25, r_flansch=29.5, t_flansch=6.0, r_schr=24.0, x_vorn=25.5, frei=(165.0, 245.0), w_flach=25.0, flach=3.6)
W_KERN_J3 = dict(schrauben=(0.0, 180.0), tasche=270.0)      # Tasche zeigt zu J2 (Kabel aussen auf Platte L)
R_TASCHE, W_TASCHE = (9.0, 16.5), 27.0             # Tasche im Kern r 9..16 (aussen offen), +-27°
R_SCHLITZ = (11.5, 16.5)                           # Schlitz in der Platte (innen davon die Nabe r 11 aussen)

# Endschalter J2 / J3 (kabelkonzept.md: Mikroschalter KW11 als Öffner, Prinzip wie J1 mit Halbmond): axial. Die Rolle
# greift durch ein Fenster der festen Platte L auf eine Nockenbahn in der linken Aussenfläche (y -33) der drehenden
# Scheibe: hoch = gedrückt (Gelenkwinkel > 0), Mulde = frei (< 0). Referenz = Flanke bei 0, in der Mitte des Bereichs.
# Der Schalter liegt aussen an einer Wand, die mit der Platte gedruckt wird; M2 x 12 von aussen, Muttern innen.
KW11 = dict(l=19.9, h=9.5, t=6.4, rolle_r=2.35, rolle_b=4.4, rolle_frei=10.0, rolle_ende=0.6, loch=(5.1, 14.6),
            loch_kante=3.1, vorlauf=2.5)        # ausgemessen 07.12.2026 (docs/messung-kw11.html, basis_j1.py)
R_ROLLE, R_NOCKE = 58.0, (55.0, 61.0)          # Rollenmitte (Rolle 4,4 breit: r 55,8..60,2); Bahn ±0,8 breiter (Gutachten R1)
Y_HOCH, Y_TIEF, Y_ROLLE = -34.3, -30.5, -31.0  # Nocke hoch / Mulde / Rollenspitze frei -> Weg 3,3 (Klick 2,5, Ende 4,0)
Y_KANTE = Y_ROLLE - KW11["rolle_frei"]          # -41: Hebelkante des Gehäuses, 2 mm in der Platte
R_WAND = (R_ROLLE + KW11["t"] / 2, R_ROLLE + KW11["t"] / 2 + 3.6)    # Wand aussen am Gehäuse (r 61,2..64,8)
T_FENSTER = (-3.0, 21.0)                        # Rolle bei t 0, Gehäuse t -0,6..19,3 (zu grösseren Winkeln)
W_RAMPE = 9.0                                   # Rampe 3,8 mm auf 9,1 mm Bogen (ca. 23°)
W_SCHALTER_J2, W_SCHALTER_J3 = 235.0, 280.0     # Rolle: J2 im Säulenrahmen, J3 im Oberarm-Rahmen (vor dem Kabel)


def _rt(c, w, r, t):
    u = (math.cos(math.radians(w)), math.sin(math.radians(w)))
    return (c[0] + u[0] * r - u[1] * t, c[1] + u[1] * r + u[0] * t)


def _block(c, w, r0, r1, t0, t1, y0, y1):
    return prisma_xz([_rt(c, w, r, t) for r, t in ((r0, t0), (r1, t0), (r1, t1), (r0, t1))], *sorted((y0, y1)))


def _radial(c, w, r0, r1, t, y, rad):
    a, b = _rt(c, w, r0, t), _rt(c, w, r1, t)
    return tbm.createCylinderOrCone(P(a[0], y, a[1]), rad * MM, P(b[0], y, b[1]), rad * MM)


def schalter_fenster(c, w):
    """Durchbruch in der Platte L (y -35..-43) für Gehäuse, Hebel und Rolle; Muttern innen bis r 53."""
    return _block(c, w, 53.0, R_WAND[0], *T_FENSTER, -(YP + TP) - 1.0, -YP + 1.0)


def schalter_wand(c, w):
    """Wand aussen auf der Platte L (mit der Platte gedruckt), 2 Löcher Ø 2,4 für M2 x 12 radial (Tropfen, 10.12.)."""
    k = _block(c, w, *R_WAND, *T_FENSTER, -(YP + TP) + 0.01, -(YP + TP) - KW11["h"] - 0.5)
    for t in (-KW11["rolle_ende"] + KW11["loch"][0], -KW11["rolle_ende"] + KW11["loch"][1]):
        tbm.booleanOperation(k, tropfen_radial(c, w, R_WAND[0] - 1.0, R_WAND[1] + 1.0, t, Y_KANTE - KW11["loch_kante"], 1.2), DIFF)
    return k


def armpunkt(c, r, w):
    return (c[0] + r * math.cos(math.radians(w)), c[1] + r * math.sin(math.radians(w)))


def sektor(c, r0, r1, w0, w1, y0, y1, n=None):
    """Ringsektor als Folge konvexer Stücke (Winkel in Grad, Rahmen des Bauteils)."""
    n = n or max(2, int(abs(w1 - w0) / 10.0) + 1)
    k = None
    for i in range(n):
        a0, a1 = w0 + (w1 - w0) * i / n, w0 + (w1 - w0) * (i + 1) / n
        t = prisma_xz([armpunkt(c, r, a) for r in (r0, r1) for a in (a0, a1)], y0, y1)
        if k is None:
            k = t
        else:
            tbm.booleanOperation(k, t, UNION)
    return k


def schlitz_platte(c, w, y0, y1):
    """Kabelschlitz in der Platte L vor der Tasche des Kerns (innen bleibt die Nabe r 11 aussen frei)."""
    return sektor(c, R_SCHLITZ[0], R_SCHLITZ[1], w["tasche"] - W_TASCHE, w["tasche"] + W_TASCHE, y0, y1, 6)


def tropfen_radial(c, w, r0, r1, t, y, rad):
    """Loch radial (im Druck der Platte waagrecht, Platte L liegt mit der Innenseite y -35 unten): Tropfen, Spitze -y."""
    k = _radial(c, w, r0, r1, t, y, rad)
    u = (math.cos(math.radians(w)), math.sin(math.radians(w)))
    m = _rt(c, w, (r0 + r1) / 2.0, t)
    s = rad / math.sqrt(2.0)
    box = tbm.createBox(adsk.core.OrientedBoundingBox3D.create(
        adsk.core.Point3D.create(m[0] * MM, (y - s) * MM, m[1] * MM), adsk.core.Vector3D.create(u[0], 0, u[1]),
        adsk.core.Vector3D.create(-u[1] / math.sqrt(2.0), 1 / math.sqrt(2.0), u[0] / math.sqrt(2.0)),
        abs(r1 - r0) * MM, rad * MM, rad * MM))
    tbm.booleanOperation(k, box, UNION)
    return k


def platte_l_j2_werkzeug(c):
    """Alles, was aus der Säulenplatte L (y -35..-43) entfernt wird: Loch Ø 32,5 für die Kern-Kassette (nimmt auch
    die alte Nabe L weg), 3 Löcher Ø 4 x 6,5 von aussen für die Einsätze des Flanschs, Fenster des Endschalters J2."""
    k = zyl_y(*c, -YP + 0.5, -(YP + TP) - 13.0, KASSETTE["r_loch"])
    # Gutachten Oberarm R3: Lochkante aussen 0,8 x 45° (Litzen schaben beim Einschieben nicht an der Kante)
    tbm.booleanOperation(k, tbm.createCylinderOrCone(P(c[0], -(YP + TP) - 0.01, c[1]), (KASSETTE["r_loch"] + 0.81) * MM,
                                                     P(c[0], -(YP + TP) + 0.8, c[1]), KASSETTE["r_loch"] * MM), UNION)
    for w in W_KERN_J2["schrauben"]:
        tbm.booleanOperation(k, zyl_y(*armpunkt(c, KASSETTE["r_schr"], w), -(YP + TP) - 0.5, -(YP + TP) + 6.5, 2.0), UNION)
    tbm.booleanOperation(k, schalter_fenster(c, W_SCHALTER_J2), UNION)
    return k


OESE_J2 = dict(r=22.0, t=(6.5, 11.5))      # Kabelbinder-Öse neben dem Bündel (Bündel t -5..5), aussen auf der Platte L


def kabelbinder_oese(c, w=None, r=None, t=None):
    """Zugentlastung J2 (10.12.): Steg 7,2 x 5 x 4 mit Tunnel 4 x 1,8 quer (Kabelbinder bis 3,6 breit). Der Binder geht
    durch den Tunnel und um das Bündel. Im Druck liegt die Platte innen unten, die Tunneldecke ist eine 4-mm-Brücke."""
    w = W_KERN_J2["tasche"] if w is None else w
    r = OESE_J2["r"] if r is None else r
    t = OESE_J2["t"] if t is None else t
    y0 = -(YP + TP)
    k = _block(c, w, r - 3.6, r + 3.6, t[0], t[1], y0 + 0.01, y0 - 4.0)
    tbm.booleanOperation(k, _block(c, w, r - 2.0, r + 2.0, t[0] - 1.0, t[1] + 1.0, y0 + 0.5, y0 - 1.8), DIFF)
    return k
