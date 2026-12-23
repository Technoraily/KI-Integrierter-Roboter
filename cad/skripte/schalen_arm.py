"""Schalen fuer Oberarm, Unterarm und Handgabel als Druckteile, Form 4 (nach hand_j6_kopf.py und arm_ansicht.py ausfuehren).

Form: schalen_form.py (Freigabe Nutzer 22.12.2026): Optik wie die Wangen der Schulter V6, kleine flache Aussenflaeche.
Druck: flache Aussenflaeche auf dem Bett, Facetten >= 45 Grad, keine Stuetzen. Wand T_SCHALE rechtwinklig zur Flaeche.
Dunkler Rand an Oberarm und Handgabel: die letzten 2 mm beim Drucken, Filamentwechsel auf Schwarz bei Hoehe FARBWECHSEL.
Halt: Magnete 6 x 3 (Wunsch Nutzer), Plaetze in schalen_magnete.py. Pruefungen: schalen_arm_pruefung.py.
Rahmen: x vorn, y rechts, z hoch bei gestrecktem Arm; J2 z 200, J3 z 400 (Z0), J5 z 655.
"""
import math
import os

T_SCHALE, H_RAND = 1.6, 2.0
exec(open(r"C:\Claude\KI-Integrierter Roboter\cad\skripte\schalen_magnete.py", encoding="utf-8").read())
FORM_S = {"__name__": "schalen_form"}
exec(open(r"C:\Claude\KI-Integrierter Roboter\cad\skripte\schalen_form.py", encoding="utf-8").read(), FORM_S)
_c, _s = (lambda g: math.cos(math.radians(g))), (lambda g: math.sin(math.radians(g)))


def ebenen_koerper(ebenen, gr=600.0, mitte=(0.0, 0.0, 480.0)):
    """Schnitt der Halbraeume n*p <= d (mm); ebenen: Liste (n, d)."""
    k = tbm.createBox(adsk.core.OrientedBoundingBox3D.create(P(*mitte), V(1, 0, 0), V(0, 1, 0), gr * MM, gr * MM, gr * MM))
    S = 3 * gr
    for n, d in ebenen:
        l = math.sqrt(sum(a * a for a in n))
        n, d = tuple(a / l for a in n), d / l
        h = (1.0, 0.0, 0.0) if abs(n[0]) < 0.9 else (0.0, 1.0, 0.0)
        u = (n[1] * h[2] - n[2] * h[1], n[2] * h[0] - n[0] * h[2], n[0] * h[1] - n[1] * h[0])
        lu = math.sqrt(sum(a * a for a in u))
        u = tuple(a / lu for a in u)
        v = (n[1] * u[2] - n[2] * u[1], n[2] * u[0] - n[0] * u[2], n[0] * u[1] - n[1] * u[0])
        t = sum(n[i] * mitte[i] for i in range(3))
        c = [mitte[i] + n[i] * (d - t + S / 2) for i in range(3)]
        tbm.booleanOperation(k, tbm.createBox(adsk.core.OrientedBoundingBox3D.create(P(*c), V(*u), V(*v), S * MM, S * MM, S * MM)), DIFF)
    return k


def norm(e):
    l = math.sqrt(sum(a * a for a in e[0]))
    return tuple(a / l for a in e[0]), e[1] / l


# Schale -> (Gelenk, Halter, Seite s, Flaeche |y| des Geruests)
HALTER = {"Schale_Oberarm_R": ("J2", "Platte_R", 1, 43.0), "Schale_Oberarm_L": ("J2", "Platte_L", -1, 43.0),
          "Schale_Unterarm_R": ("J3", "Seitenplatte_R", 1, 33.0), "Schale_Unterarm_L": ("J3", "Seitenplatte_L", -1, 33.0),
          "Schale_Handgabel_R": ("J4", "Gabel_J5_R", 1, 33.0), "Schale_Handgabel_L": ("J4", "Gabel_J5_L", -1, 33.0)}
UMRISS = {"Schale_Oberarm_R": ("UM_OA_R", 45.7), "Schale_Oberarm_L": ("UM_OA_L", 45.7), "Schale_Handgabel_R": ("UM_HG_R", 36.4), "Schale_Handgabel_L": ("UM_HG_L", 35.4)}


def koerper(g, name):
    return [b for b in GLIED[g] if b.name == name][0]


def in_k(k, x, y, z):
    return k.pointContainment(P(x, y, z)) == adsk.fusion.PointContainment.PointInsidePointContainment


def schnitt_mit(k, koerperliste, ab=0.5):
    out = {}
    for name, b in koerperliste:
        if k.boundingBox.intersects(b.boundingBox):
            t = tbm.copy(k)
            tbm.booleanOperation(t, b, adsk.fusion.BooleanTypes.IntersectionBooleanType)
            if t.faces.count and t.volume * 1000 > ab:
                q = t.boundingBox
                out[name] = (round(t.volume * 1000), [round(v / MM) for v in (q.minPoint.x, q.maxPoint.x, q.minPoint.y, q.maxPoint.y, q.minPoint.z, q.maxPoint.z)])
    return out


def frei(k, b, luft, xz=False):
    """Koerper b mit ringsum 'luft' (Verschieben in 6 Richtungen, mit xz auch schraeg in x/z) aus k schneiden."""
    s = 0.7071 * luft
    for d in [(0, 0, 0)] + [tuple(v * luft if i == j else 0 for j in range(3)) for i in range(3) for v in (1, -1)] + ([(a, 0, b_) for a in (s, -s) for b_ in (s, -s)] if xz else []):
        t = tbm.copy(b)
        m = adsk.core.Matrix3D.create()
        m.translation = V(*(a * MM for a in d))
        tbm.transform(t, m)
        if t.boundingBox.intersects(k.boundingBox):
            tbm.booleanOperation(k, t, DIFF)


def weg(k, *w):
    for b in w:
        tbm.booleanOperation(k, b, DIFF)


def groesstes(k):
    """Kleine abgetrennte Stuecke entfernen; Rueckgabe: entferntes Volumen in mm3."""
    v0 = k.volume
    ls = sorted(k.lumps, key=lambda l: l.volume)
    boxen = [l.boundingBox for l in ls[:-1]]
    v1 = ls[-1].volume
    for q in boxen:
        a, b = q.minPoint, q.maxPoint
        weg(k, quader(a.x / MM - .1, b.x / MM + .1, a.y / MM - .1, b.y / MM + .1, a.z / MM - .1, b.z / MM + .1))
    return round((v0 - k.volume) * 1000), round((v1 - k.volume) * 1000), [[round(v / MM) for v in (q.minPoint.x, q.maxPoint.x, q.minPoint.y, q.maxPoint.y, q.minPoint.z, q.maxPoint.z)] for q in boxen]


def bauen(n):
    """Schale, volle Huelle (innen bis zum Geruest verlaengert) und Ebenen aus den Eckpunkten der Form."""
    s = HALTER[n][2]
    e = [norm((x[0], x[1])) for x in FORM_S["huelle"](FORM_S["PUNKTE"][n])]
    offen = [i for i, (q, d) in enumerate(e) if q[1] * s < -0.99 or (q[2] < -0.99 and "Oberarm" not in n)]
    voll = ebenen_koerper([(q, d + 6.0 if q[1] * s < -0.99 else d) for q, d in e])
    k = ebenen_koerper(e)
    weg(k, ebenen_koerper([(q, d + 8.0 if i in offen else d - T_SCHALE) for i, (q, d) in enumerate(e)]))
    return k, voll, e


def rand_bauen(n):
    """Dunkler Rand: letzte 2 mm zum Geruest hin, buendig (ein Ueberstand von 1,5 mm gab an jeder Ecke eine duenne Lippe)."""
    um, y0 = UMRISS[n]
    s, um, zg = HALTER[n][2], FORM_S["_konvex2"](FORM_S[um]), FORM_S["ZG"]
    m = len(um)
    fuge = ["Handgabel" in n and um[i][1] == um[(i + 1) % m][1] == zg for i in range(m)]
    inn = FORM_S["versatz"](um, [-9.0 if f else T_SCHALE for f in fuge])
    k = ebenen_koerper([(x[0], x[1]) for x in FORM_S["huelle"]([(a, s * y, b) for a, b in um for y in (y0, y0 - H_RAND)])])
    weg(k, ebenen_koerper([(x[0], x[1]) for x in FORM_S["huelle"]([(a, s * y, b) for a, b in inn for y in (y0 - 9.0, y0 + 9.0)])]))
    return k


SCH, VOLL, EBENEN_S, RAND_S = {}, {}, {}, {}
for _n in HALTER:
    SCH[_n], VOLL[_n], EBENEN_S[_n] = bauen(_n)
    if _n in UMRISS:
        RAND_S[_n] = rand_bauen(_n)
DECK_S = {n: max(abs(p[1]) for p in FORM_S["PUNKTE"][n]) for n in HALTER}
FARBWECHSEL = {n: round(DECK_S[n] - UMRISS[n][1], 1) for n in UMRISS}             # Druckhoehe, ab der schwarz gedruckt wird

# ---------------------------------------------------------------- Auflagen
# Auflagen am Gehaeuse J4 (0,3 mm Luft): die Magnete des Unterarms sitzen nahe beisammen, ohne Auflage wippt die Schale
AUFLAGE = {"Schale_Unterarm_R": [(-42.0, 531.0), (-15.0, 556.0)], "Schale_Unterarm_L": [(-35.0, 531.0), (-10.0, 556.0)],
           "Schale_Handgabel_R": [(12.0, 640.0)], "Schale_Oberarm_L": [(25.0, 380.0)]}      # Gutachten: kippten sonst beim Druecken
AUFLAGE_AUF = {"Schale_Handgabel_R": ["Lasche_J5"], "Schale_Oberarm_L": ["Platte_L"]}      # sonst Gehaeuse J4
AUFLAGE_OK = {}
for n, pkt in AUFLAGE.items():
    s = HALTER[n][2]
    for x, z in pkt:
        yg = 0.0                                                                  # hoechster Punkt des Gehaeuses unter der Auflage
        for nm in AUFLAGE_AUF.get(n, ("Body1", "Gehaeuse_J4_oben")):
            t = zyl_y(x, z, *sorted((s * 30.0, s * 80.0)), 5.0)
            tbm.booleanOperation(t, koerper(HALTER[n][0], nm), adsk.fusion.BooleanTypes.IntersectionBooleanType)
            if t.faces.count:
                yg = max(yg, abs(t.boundingBox.minPoint.y) / MM, abs(t.boundingBox.maxPoint.y) / MM)
        za = zyl_y(x, z, *sorted((s * (yg + 0.3), s * (DECK_S[n] - 0.5))), 5.0)    # ebenes Ende, sonst gibt es duenne Keile
        AUFLAGE_OK["%s %d/%d" % (n[7:], x, z)] = [round(abs(v) / MM, 1) for v in (za.boundingBox.minPoint.y, za.boundingBox.maxPoint.y)]
        tbm.booleanOperation(SCH[n], za, UNION)

# Vordere Lasche der rechten Unterarm-Schale (54 x 42 mm, nur an einer Seite gehalten): innen bis x 47,6 verdickt,
# 0,6 mm Luft zum Gehaeuse J4 (Gutachten R2: Rippen passten dort nicht)
_r = quader(47.6, 51.0, -7.5, 34.0, 521.5, 569.0)
tbm.booleanOperation(_r, VOLL["Schale_Unterarm_R"], adsk.fusion.BooleanTypes.IntersectionBooleanType)
tbm.booleanOperation(SCH["Schale_Unterarm_R"], _r, UNION)

# ---------------------------------------------------------------- Ausschnitte
for _n in ("Schale_Unterarm_R", "Schale_Unterarm_L"):
    _dr = zyl_u(0, 0, 170.0, 180.0, 49.0)
    tbm.booleanOperation(_dr, quader(-60.0, 48.0, -60.0, 60.0, Z0 + 160.0, Z0 + 190.0), adsk.fusion.BooleanTypes.IntersectionBooleanType)
    if _n[-1] == "R":
        weg(SCH[_n], quader(-49.0, 48.0, -9.0, 0.0, Z0 + 170.0, Z0 + 180.0))          # unter der Achse gerade, sonst duenne Spitze
    weg(SCH[_n], _dr, quader(30.0, 60.0, -35.0, 35.0, Z0 + 175.5, Z0 + 180.0))      # Drehteil J4, Flanschecken der Gabeln r 47,4
    # Vorn neben den Seitenplatten: gerade Kante bei |y| 33,8, darunter bleiben die Platten sichtbar
    weg(SCH[_n], quader(-5.0, 60.0, *_yq(1 if _n[-1] == "R" else -1, -9.0, 33.8), Z0 + 60.0, Z0 + 121.5))
    for _k, _l in (("Seitenplatte_" + _n[-1], 0.6), ("Body1", 0.3), ("Gehaeuse_J4_oben", 0.3)):
        frei(SCH[_n], koerper("J3", _k), _l)
weg(SCH["Schale_Unterarm_L"], quader(-60.5, -40.0, -30.0, 1.0, Z0 + 175.4, Z0 + 180.0))                          # Schraubenkoepfe KW11 J4
KABEL_S = [b for b in OA.bRepBodies if b.name.startswith("Kabel_Platzhalter")]
for _r in (SCH["Schale_Oberarm_L"], RAND_S["Schale_Oberarm_L"]):                   # Kabel: Kerbe zur Platte hin offen (Schale geht seitlich ab)
    weg(_r, quader(-24.0, 6.5, -54.7, -40.0, 240.0, 285.0), quader(-26.5, -23.9, -54.7, -40.0, 240.0, 271.45))   # Ecke daneben 0,6 mm gebrochen
    frei(_r, koerper("J2", "Platte_L"), 0.6)
for _r in (SCH["Schale_Handgabel_R"], RAND_S["Schale_Handgabel_R"]):               # Handkopf bei J5 +100 bis +112, Kerbe zur Gabel hin offen
    weg(_r, quader(54.0, 64.0, 33.0, 50.5, 602.0, 643.0))
frei(SCH["Schale_Unterarm_R"], koerper("J3", "Exzenter_J4"), 0.8)
frei(SCH["Schale_Unterarm_R"], koerper("J3", "Body18"), 1.0)                     # Doppelrad J4
# ---------------------------------------------------------------- Magnetzapfen (Plaetze: schalen_magnete.py)
TRAEGER = {n: [HALTER[n][1]] for n in HALTER}
TRAEGER["Schale_Handgabel_R"].append("Lasche_J5")
ZAPFEN_S = []
for n in SCH:
    for h in TRAEGER[n]:
        s, yf, pkt = MAG_SCHALEN[h]
        for x, z in pkt:
            ZAPFEN_S.append((n, h, s, yf, x, z))
            za = zyl_y(x, z, *sorted((s * (yf + MAG_LUFT), s * (DECK_S[n] - 0.5))), 5.0)
            tbm.booleanOperation(za, VOLL[n], adsk.fusion.BooleanTypes.IntersectionBooleanType)
            tbm.booleanOperation(SCH[n], za, UNION)
frei(SCH["Schale_Handgabel_R"], koerper("J4", "Riemen_J5_3M"), 1.6, True)               # Zapfen x -21 / z 626 neben dem Riemen (Zaehne fehlen im CAD)
for n, h, s, yf, x, z in ZAPFEN_S:                                                # Magnettaschen zuletzt
    weg(SCH[n], zyl_y(x, z, *sorted((s * (yf - 1.0), s * (yf + MAG_LUFT + MAG_ZAPFEN))), MAG_D / 2))
REST = {n: groesstes(k) for n, k in SCH.items() if k.lumps.count > 1}
TEIL_S = {}                                                                       # fertige Druckteile: Schale mit Rand, 1 Koerper
for n, k in SCH.items():
    TEIL_S[n] = tbm.copy(k)
    if n in RAND_S:
        tbm.booleanOperation(TEIL_S[n], RAND_S[n], UNION)


def stl_schalen():
    """STL in Drucklage (flache Aussenflaeche unten)."""
    global ZIEL_UF
    for i in range(root.occurrences.count - 1, -1, -1):
        if root.occurrences.item(i).component.name == "_STL_Schalen_Arm":
            root.occurrences.item(i).deleteMe()
    o = root.occurrences.addNewComponent(adsk.core.Matrix3D.create())
    o.component.name = "_STL_Schalen_Arm"
    alt, ZIEL_UF = ZIEL_UF, r"C:\Claude\KI-Integrierter Roboter\cad\export\stl\Schalen_Arm"
    os.makedirs(ZIEL_UF, exist_ok=True)
    stl_ablage(o, {n: (k, -90 * HALTER[n][2]) for n, k in TEIL_S.items()})
    ZIEL_UF = alt


def schalen_eintragen():
    """Fuellt SCHALEN je Glied. Auch vor app_export() und den Karten in arm_sperren.py noetig, sonst fehlen die Schalen dort."""
    for g in SCHALEN:
        SCHALEN[g].clear()
    for n, k in SCH.items():
        SCHALEN[HALTER[n][0]][n] = k
        if n in RAND_S:
            SCHALEN[HALTER[n][0]][n.replace("Schale", "Rand")] = RAND_S[n]
    return {g: sorted(v) for g, v in SCHALEN.items()}


def ansicht_schalen(pose):
    schalen_eintragen()
    return ansicht_bauen(pose)


ERGEBNIS_S = {"teile": {n: (k.lumps.count, round(k.volume * 1.24)) for n, k in TEIL_S.items()}, "rest": REST, "auflage": AUFLAGE_OK, "farbwechsel": FARBWECHSEL}
