"""Gehäuse und Räder J4 (22.12.2026). Nach unterarm_j4_bauraum, unterarm_fuss_j3, unterarm_platten im selben Namensraum.

u = Abstand zu J3 entlang des Unterarms. Teile (Drucklage):
  Gehaeuse_J4_unten  u 120..142,5  Boden 8 (Motor, Lager A 6806, Exzenter), Rand, Blöcke für die Seitenplatten (Boden unten)
  Gehaeuse_J4_oben   u 142,5..169  Boden 8 = Wand B (Lager B 6808, Exzenter), Rand (Wand B unten)
  Rad_J4_Z64         u 143,1..174  Zahnkranz 3M Z64 + Zapfen r 20 für Lager B, oben 6 Einsätze für den vorderen Unterarm
  Zapfen_J4          u 121,6..157   r 15 im Lager A, Absatz r 15,8 hält das Rad; gesteckt, zwischen den Lagern gefangen
  Exzenter_J4 (2x)   hält die Stange Ø 8 des Doppelrads, e = 1,2: spannt den 3M-Riemen, 24 Stellungen
  Pendel_J4, Anschlagbock_J4  Endanschlag bei +-184° (J4 dreht +-180°, ein fester Anschlag ginge nicht) und Endschalter KW11
GT2 wird über die Langlöcher des Motors gespannt (+-2,5 mm).
Anschlag: Die Nase am vorderen Flansch (NASE_J4, gehört zum Teil Flansch_vorn) drückt das Pendel je nach Drehrichtung zur
einen oder anderen Seite, bis es am Bock ansteht. Nur bei positiver Drehung drückt sein Schwanz den Schalter: Klick bei ca. +180°.
"""
E_EX, R_EX, R_EXF, R_EXS = 1.2, 8.0, 18.2, 13.5
ud4 = (D4[0] / math.hypot(*D4), D4[1] / math.hypot(*D4))
_a = math.dist(M4, D4)
uw4 = ((M4[0] - D4[0]) / _a, (M4[1] - D4[1]) / _a)
PFOSTEN = [(41.0, 12.0), (41.0, -12.0), (-48.0, 53.0), (-60.0, -30.0)]
U_T = 142.5                                           # Trennebene
VER = lambda k, *w: [tbm.booleanOperation(k, x, UNION) for x in w]
WEG = lambda k, *w: [tbm.booleanOperation(k, x, DIFF) for x in w]


def pu(pts, u0, u1):
    return prisma_xy(pts, Z0 + u0, Z0 + u1)


def huelle_xy(pts):
    pts = sorted(set((round(a, 4), round(b, 4)) for a, b in pts))
    def halb(pp):
        o = []
        for p in pp:
            while len(o) > 1 and (o[-1][0] - o[-2][0]) * (p[1] - o[-2][1]) - (o[-1][1] - o[-2][1]) * (p[0] - o[-2][0]) <= 0:
                o.pop()
            o.append(p)
        return o[:-1]
    return halb(pts) + halb(pts[::-1])


def lang_u(c, d, hub, r, u0, u1):                     # Langloch entlang d
    n = (-d[1], d[0])
    k = zyl_u(c[0] - hub * d[0], c[1] - hub * d[1], u0, u1, r)
    e = [(c[0] + a * hub * d[0] + b * r * n[0], c[1] + a * hub * d[1] + b * r * n[1]) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
    VER(k, zyl_u(c[0] + hub * d[0], c[1] + hub * d[1], u0, u1, r), pu(e, u0, u1))
    return k


def zahnrad_u(c, u0, u1, zz, teil, pld, tiefe, rg):
    ra = zz * teil / math.pi / 2 - pld
    k, rc = zyl_u(*c, u0, u1, ra), ra - tiefe + rg
    for i in range(zz):
        w = 2 * math.pi * i / zz
        WEG(k, zyl_u(c[0] + rc * math.cos(w), c[1] + rc * math.sin(w), u0 - 1, u1 + 1, rg))
    return k, ra


kr = lambda c, r, n=16: [(c[0] + r * math.cos(2 * math.pi * (i + .5) / n), c[1] + r * math.sin(2 * math.pi * (i + .5) / n)) for i in range(n)]
EX_W = [math.atan2(ud4[1], ud4[0]) + math.radians(w) for w in (0.0, 60.0, -60.0)]      # 3 Einsätze: 0, 60, -60° -> 8 x 3 Stellungen
EX_P = [(D4[0] + R_EXS * math.cos(w), D4[1] + R_EXS * math.sin(w)) for w in EX_W]

# ---------------- Gehäuse unten
def umriss_unten(d):                                  # d = Abzug nach innen
    m = 24.0 - d
    q = [(M4[0] + a * m, M4[1] + b * m) for a in (-1, 1) for b in (-1, 1)]
    return huelle_xy(kr(D4, 29.8 - d) + q + kr(PFOSTEN[2], 8.0 - d) + kr(PFOSTEN[3], 8.0 - d))


gu = pu(umriss_unten(0.0), 120.0, U_T)
WEG(gu, pu(umriss_unten(2.4), 128.0, U_T + 1))
_vorn = quader_u(-20.0, 47.0, -24.8, 24.8, 120.0, U_T)
WEG(_vorn, quader_u(-30.0, 44.6, -22.4, 22.4, 128.0, U_T + 1))
VER(gu, _vorn)
WEG(gu, quader_u(-30.0, 11.9, -22.4, 22.4, 128.0, U_T + 1))                               # Durchgang zwischen den Räumen
WEG(gu, pu(umriss_unten(2.4), 128.0, U_T + 1))
for s in (-1, 1):
    VER(gu, quader_u(12.0, 37.0, *sorted((s * 16.2, s * 24.8)), 120.0, U_T))
    x0 = X_HINTEN[1] - 0.1 if s > 0 else X_HINTEN[-1] - 0.1
    WEG(gu, quader_u(x0, 60.0, *sorted((s * 24.8, s * 70.0)), 119.0, U_T + 1))            # Platz der Seitenplatten
WEG(gu, quader_u(-24.0, 11.9, 22.0, 33.0, 128.0, U_T + 1))                               # Randstück am Rad GT2 (sonst Splitter)
for i, p in enumerate(PFOSTEN):
    VER(gu, zyl_u(*p, 120.0, U_T, 5.6 if i < 2 else 8.0))
WEG(gu, zyl_u(0, 0, 119.0, 130.0, 18.5), zyl_u(0, 0, 121.6, 130.0, 21.1))              # Schulter 1,6
WEG(gu, zyl_u(*D4, 119.0, 130.0, R_EX + 0.1), lang_u(M4, uw4, 2.5, 11.3, 119.0, 130.0))
MS4 = [(M4[0] + a * 15.5, M4[1] + b * 15.5) for a, b in ((-1, -1), (1, -1))]     # 2 Schrauben (Gutachten R1 Nr. 3):
# die 4. läge im Lager A, die 3. unter dem GT2-Riemen und wäre zum Spannen nicht erreichbar. Kippzug 70 N x 16 mm / 36 mm = 31 N, reicht
for p in MS4:
    WEG(gu, lang_u(p, uw4, 2.5, 1.7, 119.0, 130.0), lang_u(p, uw4, 2.5, 3.2, 124.0, 130.0))
for p in EX_P:
    WEG(gu, zyl_u(*p, 119.0, 126.0, 2.0))
for i, p in enumerate(PFOSTEN):                       # M3 x 20 von unten: Kopf bei u 128,5, 14 im Pfosten, 6 im Einsatz oben
    WEG(gu, zyl_u(*p, 119.0, 128.5, 3.25), zyl_u(*p, 119.0, U_T + 1, 1.7))
    if i > 1:
        WEG(gu, zyl_u(*p, U_T - 2.0, U_T + 1, 5.7))                                       # zentriert das obere Gehäuse
for s, n in ((1, "R"), (-1, "L")):
    for x, u in OBEN[s]:
        WEG(gu, zyl_y(x, Z0 + u, *sorted((s * 18.5, s * 26.0)), 2.0))
WEG(gu, prisma_xz([(-65.5, Z0 + 119.0), (-65.5, Z0 + 120.0), (-75.0, Z0 + 136.5), (-75.0, Z0 + 119.0)], -45.0, 45.0))   # 60° statt flacher Decke
WEG(gu, _mk4)                                         # Platz für Motor J3 bei -113°
# Oberarm-Platte R bei J3 = -111..-115° samt 1,5 mm Luft ausnehmen (Schwenkprüfung 22.12.)
_pr = [b for b in OA.bRepBodies if b.name == "Platte_R"][0]
for w in (-115.0, -114.0, -113.0, -112.0, -111.0, -110.0):
    for dy in (0.0, -1.5):
        q = tbm.copy(_pr)
        m = adsk.core.Matrix3D.create()
        m.setToRotation(math.radians(-w), V(0, 1, 0), P(J3C[0], 0, J3C[1]))
        m.translation = V(m.translation.x, m.translation.y + dy * MM, m.translation.z)
        tbm.transform(q, m)
        if q.boundingBox.intersects(gu.boundingBox):
            WEG(gu, q)
# ---------------- Gehäuse oben
# Pendelanschlag: Richtung, Radius Drehpunkt, Länge der Spitze, halbe Breite, Ausschlag
PH, RP_P, L_SP, B_P, BETA = math.radians(220.0), 50.0, 29.2, 3.2, 13.8
lok = lambda r, t: (r * math.cos(PH) - t * math.sin(PH), r * math.sin(PH) + t * math.cos(PH))
def umriss_oben(d):
    q = kr((0, 0), 39.8 - d, 24) + kr(D4, 18.4 - d)
    for p in PFOSTEN:
        q += kr(p, 5.6 - min(d, 2.4))
    q += kr(lok(RP_P, 0.0), 6.2 - min(d, 2.4))        # Fleisch um den Drehpunkt des Pendels
    return huelle_xy(q)


go = pu(umriss_oben(0.0), U_T, 169.0)
WEG(go, pu(umriss_oben(2.4), U_T - 1, 161.0))
for i, p in enumerate(PFOSTEN):
    VER(go, zyl_u(*p, U_T - (1.8 if i > 1 else 0.0), 169.0, 5.6))
    WEG(go, zyl_u(*p, U_T - 3.0, U_T + 6.5, 2.0))
# ---------------- Anschlag und Schalter J4 (Oberseite Wand B, Richtung PH, lokal r = radial, t = quer dazu)
D_ROLLE, SPIEL_R = 14.0, 0.4                          # Rolle 14 mm hinter dem Drehpunkt, 0,4 mm Luft in Mittelstellung
T_ROLLE = -(B_P + SPIEL_R + 2.35)
T_KANTE = T_ROLLE + 2.35 - 10.0                       # Hebelkante des Schalters (Rolle frei 10,0 darüber)
R_SW = (RP_P + D_ROLLE + 0.6 - 19.9, RP_P + D_ROLLE + 0.6)
SW_LOCH = [lok(R_SW[1] - x, T_KANTE - 3.1) for x in (5.1, 14.6)]
BOCK_S = [lok(RP_P, 0.0), lok(37.0, 11.5), lok(37.0, -11.5)]          # M3 x 12 Senkkopf, der erste ist der Drehpunkt
for p in BOCK_S:
    WEG(go, zyl_u(*p, 162.8, 170.0, 2.0))
for p in SW_LOCH:
    WEG(go, zyl_u(*p, 162.6, 170.0, 0.85))            # M2 x 12 schneidet sich 5,6 mm ins PLA
for x in (-57.5, -51.5):                              # Kabelbinder für das Schalterkabel
    WEG(go, quader_u(x - 1.0, x + 1.0, -6.0, -2.0, 160.0, 170.0))


def dreh_p(k, grad):                                  # um den Drehpunkt des Pendels
    q = tbm.copy(k)
    m = adsk.core.Matrix3D.create()
    m.setToRotation(math.radians(grad), V(0, 0, 1), P(*BOCK_S[0], 0))
    tbm.transform(q, m)
    return q


def dreh_u(k, grad):                                  # um die Achse J4
    q = tbm.copy(k)
    m = adsk.core.Matrix3D.create()
    m.setToRotation(math.radians(grad), V(0, 0, 1), P(0, 0, 0))
    tbm.transform(q, m)
    return q


# Pendel: gerader Hebel, Spitze als Bogen um den Drehpunkt (r 20,8 zur Achse), Auge Ø 14
_ws = math.asin(B_P / L_SP)
_sp = [lok(RP_P - L_SP * math.cos(a), L_SP * math.sin(a)) for a in (_ws * i / 4.0 for i in range(-4, 5))]
pendel = pu([lok(RP_P + 17.5, -B_P)] + _sp + [lok(RP_P + 17.5, B_P)], 169.4, 172.6)
VER(pendel, zyl_u(*BOCK_S[0], 169.4, 172.6, 7.0))
WEG(pendel, zyl_u(*BOCK_S[0], 169.0, 173.0, 3.65))
# Bock: Deckplatte 2,3 dick (liegt auf dem Bett), 2 Backen, Zapfen Ø 7 als Lager des Pendels
_cb, _sb = math.cos(math.radians(BETA)), math.sin(math.radians(BETA))
def backe(v):
    f = lambda a: lok(RP_P - a * _cb - B_P * _sb * -1.0, v * (a * _sb + B_P * _cb))      # Flanke des Pendels bei vollem Ausschlag
    return pu([f(7.99), f(25.29), lok(26.2, v * 17.0), lok(43.0, v * 17.0)], 169.0, 173.0)


# einfaches T aus rechten Winkeln, im Slicer gerade ausgerichtet (zwei Fassungen mit schrägen Ecken gaben Splitter)
_eck = lambda r0, r1, tt: pu([lok(r0, -tt), lok(r1, -tt), lok(r1, tt), lok(r0, tt)], 172.9, 175.2)
bock = _eck(26.2, 43.0, 17.0)                         # innen bis r 26,2 (Gutachten R1 Nr. 1): stützt das Pendel nahe an der Nase
VER(bock, _eck(42.0, RP_P, 7.0), zyl_u(*BOCK_S[0], 172.9, 175.2, 7.0))
VER(bock, backe(1.0), backe(-1.0), zyl_u(*BOCK_S[0], 169.0, 173.0, 3.5))
for p in BOCK_S:
    WEG(bock, zyl_u(*p, 168.0, 176.0, 1.7), tbm.createCylinderOrCone(P(*p, Z0 + 173.4), 1.7 * MM, P(*p, Z0 + 175.3), 3.3 * MM))
NASE_J4 = dict(r=(20.5, 24.8), u=(169.8, 174.5), winkel=math.degrees(PH) + 180.0)      # an Flansch_vorn, Lage bei J4 = 0
_nw = math.radians(NASE_J4["winkel"])
_nq = lambda r, t: (r * math.cos(_nw) - t * math.sin(_nw), r * math.sin(_nw) + t * math.cos(_nw))
# Flanken der Nase liegen am Ende (184°) flach am ausgeschlagenen Pendel an: innen 2,65, aussen 1,3 mm halbe Breite
_nf = []
for r in (20.5, 24.8):
    t_ = (RP_P - r) * math.tan(math.radians(BETA)) - B_P / _cb                      # Flanke im Rahmen des Pendels bei Radius ~r
    w_ = math.atan2(t_, r) - math.radians(4.0)
    _nf.append((math.hypot(r, t_), w_))
nase = pu([_nq(r * math.cos(w), v * r * math.sin(w)) for v, (r, w) in ((-1, _nf[0]), (-1, _nf[1]), (1, _nf[1]), (1, _nf[0]))], *NASE_J4["u"])
NASE_J4["halbe_breite"] = [round(r * math.sin(w), 2) for r, w in _nf]
WEG(go, zyl_u(0, 0, 160.0, 170.0, 23.5), zyl_u(0, 0, 160.0, 167.4, 26.1), zyl_u(*D4, 160.0, 170.0, R_EX + 0.1))
for p in EX_P:
    WEG(go, zyl_u(*p, 163.0, 170.0, 2.0))
# ---------------- Rad Z64, Zapfen, Exzenter
rad, _ra64 = zahnrad_u((0, 0), 143.1, 160.0, 64, 3.0, 0.381, 1.17, 0.95)
VER(rad, zyl_u(0, 0, 143.1, 144.5, _ra64 + 1.5), zyl_u(0, 0, 159.9, 160.4, 21.3), zyl_u(0, 0, 160.3, 173.21, 19.96),      # R1 Nr. 4 und 10: Untermass, Bund nur am Innenring
    tbm.createCylinderOrCone(P(0, 0, Z0 + 173.2), 19.96 * MM, P(0, 0, Z0 + 174.0), 19.16 * MM))
_kg = tbm.createCylinderOrCone(P(0, 0, Z0 + 156.99), 15.05 * MM, P(0, 0, Z0 + 169.2), 8.0 * MM)   # 60°-Dach statt Stufe
WEG(rad, zyl_u(0, 0, 142.0, 157.0, 15.05), _kg, zyl_u(0, 0, 150.0, 175.0, 8.0))
# 10° + 60°: Platz für die Nase bei 40° und den Kabelkanal im vorderen Flansch (bei 250° bleibt der Einsatz leer)
RAD_S = [(13.9 * math.cos(math.radians(60 * i + 10)), 13.9 * math.sin(math.radians(60 * i + 10))) for i in range(6)]
for p in RAD_S:
    WEG(rad, zyl_u(*p, 167.5, 175.0, 2.0))
zapfen = zyl_u(0, 0, 122.39, 156.8, 14.98)
VER(zapfen, tbm.createCylinderOrCone(P(0, 0, Z0 + 121.6), 14.18 * MM, P(0, 0, Z0 + 122.4), 14.98 * MM))
# ein durchgehender Absatz r 15,8 zwischen Lager A und Rad (zwei schmale Bunde fielen bei der Druckprüfung durch);
# der GT2-Riemen läuft bei u 130,7..140,7 daran vorbei, auch in der lockersten Stellung
VER(zapfen, zyl_u(0, 0, 128.6, 143.0, 15.8))
WEG(zapfen, zyl_u(0, 0, 120.0, 158.0, 8.0))


def exzenter(u_f, s):                                 # u_f = Aussenfläche der Wand, s = +1 nach aussen Richtung +u
    q = lambda a, b: sorted((u_f + s * a, u_f + s * b))
    k = zyl_u(*D4, *q(0.0, 3.0), R_EXF)
    VER(k, zyl_u(*D4, *q(-8.0, 0.0), R_EX))
    c = (D4[0] + E_EX * ud4[0], D4[1] + E_EX * ud4[1])
    _z = lambda a: P(*c, Z0 + u_f + s * a)
    VER(k, tbm.createCylinderOrCone(_z(-8.0), 6.2 * MM, _z(-8.8), 5.0 * MM))           # Anlauf nur am Innenring
    WEG(k, zyl_u(*c, *q(-10.0, 1.5), 4.05))
    for i in range(8):
        w = EX_W[0] + math.pi / 4 * i
        WEG(k, zyl_u(D4[0] + R_EXS * math.cos(w), D4[1] + R_EXS * math.sin(w), *q(-1.0, 4.0), 1.7))
    return k


ex_u, ex_o = exzenter(120.0, -1), exzenter(169.0, 1)
G4 = {"Gehaeuse_J4_unten": (gu, 0), "Gehaeuse_J4_oben": (go, 180), "Rad_J4_Z64": (rad, 0), "Zapfen_J4": (zapfen, 180),
      "Exzenter_J4": (ex_u, 0), "Pendel_J4": (pendel, 0), "Anschlagbock_J4": (bock, 180), "Exzenter_J4_oben_Kontrolle": (ex_o, 180)}
# ---------------- Nachbarn als Kaufteile
def ring_u(u0, u1, ra, ri):
    k = zyl_u(0, 0, u0, u1, ra)
    WEG(k, zyl_u(0, 0, u0 - 1, u1 + 1, ri))
    return k


KAUF = {"Lager_6806_A": ring_u(121.6, 128.6, 21.0, 15.0), "Lager_6808_B": ring_u(160.4, 167.4, 26.0, 20.0),
        "Motor_J4": BR["Motor_J4"], "Stange_J4": zyl_u(D4[0] + E_EX * ud4[0], D4[1] + E_EX * ud4[1], 119.0, 170.0, 4.0),
        "Seitenplatte_R": PLATTEN["Seitenplatte_R"][0], "Seitenplatte_L": PLATTEN["Seitenplatte_L"][0]}
_sk = lambda r0, r1, t0, t1, u0, u1: pu([lok(r0, t0), lok(r1, t0), lok(r1, t1), lok(r0, t1)], u0, u1)
KAUF["Endschalter_KW11"] = _sk(*R_SW, T_KANTE - 9.5, T_KANTE, 169.0, 175.4)
for i, p in enumerate(SW_LOCH):
    KAUF["Kopf_M2_%d" % i] = zyl_u(*p, 175.4, 177.4, 1.95)
KAUF["Rolle_KW11"] = zyl_u(*lok(RP_P + D_ROLLE, T_ROLLE), 170.0, 174.4, 2.35)
KAUF["Nase_J4_Kontrolle"] = nase
_dq = [b for b in OA.bRepBodies if b.name.startswith("Doppelrad_GT2Z72")][0]
_dk = tbm.copy(_dq)                                    # y -> u: Achse J3 (x 0, z 400) auf D4, y 43,8 -> u 129
_m = adsk.core.Matrix3D.create()
_m.setWithCoordinateSystem(P(D4[0] + E_EX * ud4[0], D4[1] + E_EX * ud4[1], Z0 + 85.2), V(1, 0, 0), V(0, 0, 1), V(0, -1, 0))
_vor = adsk.core.Matrix3D.create()
_vor.translation = V(-J3C[0] * MM, 0, -J3C[1] * MM)
tbm.transform(_dk, _vor)
tbm.transform(_dk, _m)
KAUF["Doppelrad"] = _dk


def riemen_u(a, ra, b, rb, u0, u1, t):                # voller Riemenumriss (konvexe Hülle) minus Innenseite, t = Rücken
    c = lambda d: pu(huelle_xy(kr(a, ra + d, 48) + kr(b, rb + d, 48)), u0, u1)
    k = c(t)
    WEG(k, c(0.05))
    return k


for _n, _e in (("innen", -E_EX), ("aussen", E_EX)):    # beide Endlagen der Spannung
    _d = (D4[0] + _e * ud4[0], D4[1] + _e * ud4[1])
    KAUF["Riemen_GT2_" + _n] = riemen_u(_d, 22.92, (_d[0] + 51.3 * uw4[0], _d[1] + 51.3 * uw4[1]), 6.4, 130.7, 140.7, 1.1)
    KAUF["Riemen_3M_" + _n] = riemen_u(_d, 7.64, (0, 0), 30.56, 144.7, 159.7, 1.8)
_egal = lambda a, b: "Riemen" in a and "Riemen" in b or any("Riemen" in x for x in (a, b)) and any(x.startswith(("Doppel", "Rad_")) for x in (a, b))
# ---------------- Prüfungen
SCHNITT_FEHLER.clear()
alle4 = [(n, k) for n, (k, _w) in G4.items()] + list(KAUF.items())
INNEN4 = {}
for i, (a, ka) in enumerate(alle4):
    for b, kb in alle4[i + 1:]:
        if ka.boundingBox.intersects(kb.boundingBox) and not _egal(a, b):
            v = _schnitt(ka, kb, (a, b))
            if v > 0.5:
                INNEN4[a + " / " + b] = round(v, 1)
SCHWENK4 = {}
for w in (-113.0, -111.0, -90.0, -60.0, 0.0, 60.0, 90.0, 120.0, 136.0, 138.0):
    m = adsk.core.Matrix3D.create()
    m.setToRotation(math.radians(w), V(0, 1, 0), P(J3C[0], 0, J3C[1]))
    for n in ("Gehaeuse_J4_unten", "Gehaeuse_J4_oben", "Exzenter_J4", "Exzenter_J4_oben_Kontrolle", "Pendel_J4", "Anschlagbock_J4",
              "Endschalter_KW11", "Kopf_M2_0", "Kopf_M2_1"):
        q = tbm.copy(G4[n][0] if n in G4 else KAUF[n])
        tbm.transform(q, m)
        for fn, f in _f3:
            if q.boundingBox.intersects(f.boundingBox):
                v = _schnitt(q, f, (n, fn, w))
                if v > 0.5:
                    SCHWENK4.setdefault(n + " / " + fn, []).append((w, round(v, 1)))
# Anschlag: Nase einmal ganz herum gegen alles Feste; Pendel in 3 Lagen; Kontakt am Ende
ANSCHLAG = {"rund": {}, "pendel": {}, "ende": {}}
_festB = {"oben": go, "bock": bock, "exz": ex_o, "schalter": KAUF["Endschalter_KW11"], "rolle": KAUF["Rolle_KW11"],
          "exz_kopf": tbm.copy(zyl_u(*EX_P[0], 172.0, 175.0, 2.8))}
for p in EX_P[1:]:
    VER(_festB["exz_kopf"], zyl_u(*p, 172.0, 175.0, 2.8))
_flv = zyl_u(0, 0, 174.0, 180.0, 24.8)
for w in range(0, 360, 6):
    q = dreh_u(nase, w)
    for n, f in _festB.items():
        if q.boundingBox.intersects(f.boundingBox) and _schnitt(q, f, ("nase", n)) > 0.3:
            ANSCHLAG["rund"].setdefault(n, []).append(w)
for w in (-BETA, -7.0, 0.0, 7.0, BETA):
    q = dreh_p(pendel, w)
    for n, f in list(_festB.items()) + [("rad", rad), ("flansch", _flv)]:
        v = _schnitt(q, f, ("pendel", n)) if q.boundingBox.intersects(f.boundingBox) else 0.0
        if v > 0.3:
            ANSCHLAG["pendel"].setdefault(n, []).append((w, round(v, 1)))
for vz in (1, -1):                                    # Drehsinn: Nase fährt mit +, das Pendel schwenkt entgegen
    for w in (182.0, 183.0, 183.8, 184.2, 185.0):
        q = dreh_u(nase, vz * w)
        ANSCHLAG["ende"][vz * w] = [round(_schnitt(q, dreh_p(pendel, b), "ende"), 1) for b in (-BETA, BETA)]
# Schaltpunkt: Hebelwinkel, bei dem die Rolle 2,5 mm gedrückt ist, und die Drehung, bei der die Nase dieses Pendel berührt
_h = lambda b: (B_P + 2.35 + D_ROLLE * math.sin(b)) / math.cos(b) - (B_P + 2.35 + SPIEL_R)
_bk = next(i / 100.0 for i in range(2000) if _h(math.radians(i / 100.0)) >= 2.5)
ANSCHLAG["klick_pendel_grad"], ANSCHLAG["rollenweg_ende"] = _bk, round(_h(math.radians(BETA)), 2)
_pk = dreh_p(pendel, -_bk)
ANSCHLAG["klick_J4_grad"] = next((w / 4.0 for w in range(680, 760) if _schnitt(dreh_u(nase, w / 4.0), _pk, "klick") > 0.1), None)
# Löcher nachprüfen: Punkte in der Lochmitte und Fleisch rundum (3,5 mm um M3, 2 mm um M2)
LOCH4 = {}
for nm, k, pp, uu, r0, wand in (("Bock->Wand", go, BOCK_S, (163.5, 168.5), 2.0, 3.5), ("KW11->Wand", go, SW_LOCH, (163.5, 168.5), 0.85, 2.0),
                                ("Bock", bock, BOCK_S, (169.5, 172.5), 1.7, 1.6)):
    for i, p in enumerate(pp):
        frei = all(PUNKT(k, *p, Z0 + u) for u in uu)
        r = r0 + 0.2
        while r < 12 and not any(PUNKT(k, p[0] + r * math.cos(a / 12.0 * math.pi), p[1] + r * math.sin(a / 12.0 * math.pi), Z0 + uu[0]) for a in range(24)):
            r += 0.1
        LOCH4["%s %d" % (nm, i)] = (frei, round(r - r0, 1), r - r0 >= wand - 0.05)
# ---------------- Ablegen
for i in range(OA.occurrences.count - 1, -1, -1):
    if OA.occurrences.item(i).component.name == "Unterarm_J4_Getriebe":
        OA.occurrences.item(i).deleteMe()
UG4 = komp_dreh(OA, "Unterarm_J4_Getriebe", 0.0, *J3C)
for n, (k, _w) in G4.items():
    ablegen(UG4, n, tbm.copy(k), "Weiss" if "Gehaeuse" in n else "Anthrazit")
for n, k in KAUF.items():
    if not n.startswith(("Seiten", "Riemen")):
        ablegen(UG4, n, tbm.copy(k), "Motor" if "Motor" in n else "Stahl")
einfuegen()
ERGEBNIS_G4 = {"innen": INNEN4, "schwenk": SCHWENK4, "anschlag": ANSCHLAG, "loecher": LOCH4, "fehler": list(SCHNITT_FEHLER),
               "teile": {n: (k.lumps.count, round(k.volume * 1.24)) for n, (k, _w) in G4.items()}}

# ---------------- STL in Drucklage
for i in range(root.occurrences.count - 1, -1, -1):
    if root.occurrences.item(i).component.name == "_STL_Unterarm_J4":
        root.occurrences.item(i).deleteMe()
_o4 = root.occurrences.addNewComponent(adsk.core.Matrix3D.create())
_o4.component.name = "_STL_Unterarm_J4"


def stl_ablage(occ, teile):                           # teile: Name -> (Körper, Drehung um x in Grad)
    for n, (k, w) in teile.items():
        if n.endswith("_Kontrolle"):
            continue
        q = tbm.copy(k)
        if n in ("Anschlagbock_J4", "Pendel_J4"):     # Kanten parallel zum Bett ausrichten
            m = adsk.core.Matrix3D.create()
            m.setToRotation(-PH, V(0, 0, 1), P(0, 0, 0))
            tbm.transform(q, m)
        m = adsk.core.Matrix3D.create()
        m.setToRotation(math.radians(w), V(1, 0, 0), P(0, 0, 0))
        tbm.transform(q, m)
        bb = q.boundingBox
        t = adsk.core.Matrix3D.create()
        t.translation = V(-(bb.minPoint.x + bb.maxPoint.x) / 2, -(bb.minPoint.y + bb.maxPoint.y) / 2, -bb.minPoint.z)
        tbm.transform(q, t)
        bf = occ.component.features.baseFeatures.add()
        bf.startEdit()
        occ.component.bRepBodies.add(q, bf)
        bf.finishEdit()
        b = occ.component.bRepBodies.item(occ.component.bRepBodies.count - 1)
        b.name = n
        o = design.exportManager.createSTLExportOptions(b, os.path.join(ZIEL_UF, n + ".stl"))
        o.meshRefinement = adsk.fusion.MeshRefinementSettings.MeshRefinementHigh
        o.isBinaryFormat = True
        design.exportManager.execute(o)
    occ.isLightBulbOn = False


stl_ablage(_o4, G4)
