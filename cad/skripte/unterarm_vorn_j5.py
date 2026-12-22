"""Vorderer Unterarm mit J5 - ECHTE TEILE (22.12.2026). Nach unterarm_gehaeuse_j4.py und unterarm_j5_bauraum.py im selben Namensraum.

Dreht mit J4. x vorn, y rechts, u entlang des Unterarms, J5-Achse quer bei u 255. Antrieb 18,75:1 (GT2 16:80, 3M 16:60).
Teile (Drucklage):
  Gabel_J5_R      Flansch zum Rad J4 (u 174..180), zwei Säulen neben dem Motor, Platte R |y| 25..33 (Aussenseite unten)
  Gabel_J5_L      Platte L (Aussenseite unten), Lager 6806 mit Kabeldurchgang, Anschlagkanten für +111,5° / -86,5°, Schalter KW11
  Rad_J5_Z60      Zahnkranz 3M + Nabe r 13 mit Sechskant für den Handzapfen (Aussenseite unten)
  Doppelrad_J5    GT2 Z80 + 3M Z16, innen wie das Doppelrad der Säule (2 x 688, Gleitbuchse 0810)
  Lasche_J5       hält Zwischenwelle und J5-Achse aussen zusammen (6804) und steht mit einem Fuss auf der Gabel R (2 x M3 x 10 Senkkopf)
  Zapfen_J5       trägt die Lasche, geklemmt mit M5 x 40 (Bund unten)
  Buchse_J5_innen / _aussen  exzentrisch 0,6 mm mit D-Loch: die D-Welle dreht beide gemeinsam, 3M-Riemen stufenlos von aussen
                  spannen (Schluessel_J5), Madenschraube M3 x 6 in der Lasche hält die Stellung. Innere Buchse auf die Welle kleben.
  Nase_J4         Anschlagnase für das Pendel, steckt im Flansch, M3 x 6 Senkkopf von vorn
Kaufteile J5: 6804 (2), 6806 (1), 688 (2), SF1-0810, D-Welle Ø 8 x 54, Anlaufscheibe 8 x 14 x 0,5, Passscheibe 20 x 28 x 0,3, NEMA 17 34 mm, Ritzel GT2 16, Riemen GT2 180/10 und 3M 207/15.
Achsial: Die Hand sitzt zwischen den Lagern R und L; deren Aussenringe liegen aussen an einem Bund 1,6 mm (y +-31,4), also beidseitig gehalten.
"""
M5, ZW5, U5 = (0.0, 202.3), (27.99, 225.06), 255.0        # Motor mittig: gerade von links einschiebbar
Y5_GT, Y5_3M = (38.0, 48.0), (50.5, 65.5)
YL5 = (66.5, 76.5)                                     # Lasche
e53 = einheit((0.0, U5), ZW5)                          # J5 -> Zwischenwelle
eM = einheit(ZW5, M5)
E_BU, R_BU = 0.6, 6.0
Y_LG = 31.4                                           # Bund der Hauptlager, sie stehen innen 0,6 vor
zq = lambda x, u, y0, y1, r: zyl_y(x, Z0 + u, *sorted((y0, y1)), r)
qu = lambda x0, x1, y0, y1, u0, u1: quader(x0, x1, y0, y1, Z0 + u0, Z0 + u1)
py = lambda pts, y0, y1: prisma_xz([(x, Z0 + u) for x, u in pts], *sorted((y0, y1)))


def pyz(pts, x0, x1):                                  # Prisma quer: Punkte (y, u)
    k = py([(y, u) for y, u in pts], x0, x1)
    m = adsk.core.Matrix3D.create()
    m.setWithCoordinateSystem(P(0, 0, 0), V(0, 1, 0), V(-1, 0, 0), V(0, 0, 1))     # x -> y
    tbm.transform(k, m)
    return k


def huelle_y(pts, y0, y1):
    return py(huelle_xy(pts), y0, y1)


def lang_q(c, d, hub, r, y0, y1):
    n = (-d[1], d[0])
    k = zq(c[0] - hub * d[0], c[1] - hub * d[1], y0, y1, r)
    VER(k, zq(c[0] + hub * d[0], c[1] + hub * d[1], y0, y1, r),
        py([(c[0] + a * hub * d[0] + b * r * n[0], c[1] + a * hub * d[1] + b * r * n[1]) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))], y0, y1))
    return k


def rad_q(c, y0, y1, zz, teil, pld, tiefe, rg):
    ra = zz * teil / math.pi / 2 - pld
    k, rc = zq(*c, y0, y1, ra), ra - tiefe + rg
    for i in range(zz):
        w = 2 * math.pi * i / zz
        WEG(k, zq(c[0] + rc * math.cos(w), c[1] + rc * math.sin(w), y0 - 1, y1 + 1, rg))
    return k, ra


nBU = (-e53[1], e53[0])                                # Mittelstellung des Exzenters: quer zur Spannrichtung
BU5 = (ZW5[0] - E_BU * nBU[0], ZW5[1] - E_BU * nBU[1])  # Mitte der Buchsenlöcher
SK_X, SK_W = 16.0, 8.0                                 # Handzapfen: Schlüsselweite bei y 31,0, Kegel 8° je Seite. Nur der Kegel trägt, Schultern haben 1 mm Luft
A_END, A_OBEN = 111.5, 86.5                             # Anschlag unten / oben (oben trifft sonst Motor J6 bei 89° auf Motor J5); nutzbar +110° / -85°, Schalter unten klickt ca. 1,5° vorher


def sechskegel(sw, y0, y1):                            # Sechskant um J5, wird von y0 nach y1 schmaler
    k = zq(0, U5, y0, y1, sw * 0.7)
    t = math.tan(math.radians(SK_W))
    for i in range(6):
        w = math.radians(30 + 60 * i)
        n = V(math.cos(w) * math.cos(math.atan(t)), math.sin(math.atan(t)), math.sin(w) * math.cos(math.atan(t)))
        c = P(math.cos(w) * sw / 2 + n.x * 20, y0 + n.y * 20, Z0 + U5 + math.sin(w) * sw / 2 + n.z * 20)
        q = V(-math.sin(w), 0, math.cos(w))
        WEG(k, tbm.createBox(adsk.core.OrientedBoundingBox3D.create(c, n, q, 40 * MM, 80 * MM, 120 * MM)))
    return k


def d_loch(c, y0, y1, r):                              # D-Welle 8 mit 0,5 Abflachung, Fläche zeigt zu J5 (unbelastete Seite)
    k = zq(*c, y0, y1, r)
    f, m = r - 0.5, (c[0] - e53[0] * (r + 4.5), c[1] - e53[1] * (r + 4.5))
    WEG(k, py([(m[0] + a * 5 * e53[0] + b * 9 * nBU[0], m[1] + a * 5 * e53[1] + b * 9 * nBU[1]) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))], y0 - 1, y1 + 1))
    return k


# ---------------- Gabel R mit Flansch
gr = zyl_u(0, 0, 174.0, 177.0, 24.8)
WEG(gr, pyz([(19.6, 173.9), (25.0, 177.02), (26.0, 177.02), (26.0, 173.9)], -26.0, 26.0))   # unten 60° statt freier Kante
VER(gr, zyl_u(0, 0, 176.9, 180.0, 24.8), qu(-34.0, 34.0, -25.0, 33.0, 177.0, 180.0))      # ausserhalb r 25 nichts unter u 177 (Gutachten J4 R1 Nr. 9)
VER(gr, qu(22.8, 34.0, -25.0, 33.0, 179.0, 196.6), qu(-34.0, -22.8, -25.0, 33.0, 179.0, 196.6))
VER(gr, huelle_y([(-34.0, 177.0), (34.0, 177.0), (34.0, 200.0), (31.0, 207.0), (-34.0, 200.0), (-30.0, 226.0)] + kr(BU5, 9.7, 48) + kr((0.0, U5), 20.0, 32), 25.0, 33.0))
for g in range(100, 113):                               # Freigang innen für den schwenkenden Werkzeugflansch (Ø 70 ab 45 mm vor J5)
    _m = adsk.core.Matrix3D.create()
    _m.setToRotation(math.radians(g), V(0, 1, 0), P(0, 0, Z0 + U5))
    _f = zyl_u(0, 0, U5 + 44.7, U5 + 60.0, 35.3)
    tbm.transform(_f, _m)
    WEG(gr, _f)
WEG(gr, pu([(3.6, 6.0), (-4.0, 8.0), (-7.5, 4.0), (-8.3, -5.0), (-9.2, -10.0), (-9.2, -14.3), (-3.2, -20.3), (3.6, -13.5)], 173.0, 181.0), zyl_u(0, 0, 173.0, 175.5, 8.0))
FL_S = [RAD_S[i] for i in (0, 1, 2, 3, 5)]             # 10, 70, 130, 190, 310°
for p in FL_S:
    WEG(gr, zyl_u(*p, 173.0, 181.0, 1.7), tbm.createCylinderOrCone(P(*p, Z0 + 178.2), 1.7 * MM, P(*p, Z0 + 180.1), 3.3 * MM))
_nk = lambda r0, r1, b, u0, u1: pu([_nq(r0, -b), _nq(r1, -b), _nq(r1, b), _nq(r0, b)], u0, u1)
WEG(gr, _nk(17.6, 26.0, 4.1, 173.0, 178.1), zyl_u(*_nq(21.0, 0), 176.0, 181.0, 1.7),
    tbm.createCylinderOrCone(P(*_nq(21.0, 0), Z0 + 178.2), 1.7 * MM, P(*_nq(21.0, 0), Z0 + 180.1), 3.3 * MM))
WEG(gr, lang_q(M5, eM, 1.5, 11.3, 24.0, 34.0))
MS5 = [(M5[0] + a * 15.5, M5[1] + b * 15.5) for a in (-1, 1) for b in (-1, 1)]
MS5 = [p for p in MS5 if math.dist(p, ZW5) > 30.0]     # die Schraube hinter dem Doppelrad entfällt: sie wäre zum Spannen nicht erreichbar
for p in MS5:
    WEG(gr, lang_q(p, eM, 1.5, 1.7, 24.0, 34.0), lang_q(p, eM, 1.5, 3.2, 29.5, 34.0))
WEG(gr, zq(*BU5, 24.0, 34.0, R_BU + 0.05))
LF5 = [(28.4, 183.4), (28.4, 191.4)]                   # Fuss der Lasche
for x, u in LF5:
    WEG(gr, zq(x, u, 26.5, 34.0, 2.0))
WEG(gr, zq(0, U5, 24.0, Y_LG, 16.1), zq(0, U5, 24.0, 34.0, 14.0))
SL5 = [(28.4, 182.5), (28.4, 191.0), (-28.4, 182.5), (-28.4, 191.0)]
for x, u in SL5:
    WEG(gr, zq(x, u, -26.0, -18.5, 2.0))
# ---------------- Gabel L: Lager 6806, Anschlagkanten bei +111,5° / -86,5°
R_STIFT, D_STIFT = 29.0, 5.0                           # Stift an der Hand (M5-Schraube), schlägt an die Kante
_w = math.radians(A_END)
_kante = lambda s, r: (s * (r * math.sin(_w) - D_STIFT / 2 * -math.cos(_w)), U5 + r * math.cos(_w) - D_STIFT / 2 * math.sin(_w))
_wo = math.radians(A_OBEN)
_kante_o = lambda r: (-(r * math.sin(_wo) + D_STIFT / 2 * math.cos(_wo)), U5 + r * math.cos(_wo) - D_STIFT / 2 * math.sin(_wo))
gl = huelle_y([(-34.0, 177.0), (34.0, 177.0), (34.0, 202.0), (-34.0, 202.0), (30.8, 208.0), (-30.8, 208.0), (30.8, 228.0), (-30.8, 228.0), _kante(1, 32.0), _kante_o(32.0), _kante(1, 26.0), _kante_o(26.0)], -33.0, -25.0)
VER(gl, zq(0, U5, -33.0, -25.0, 24.8))
WEG(gl, zq(0, U5, -Y_LG, -24.0, 21.1), zq(0, U5, -34.0, -24.0, 18.5))
for x, u in SL5:
    WEG(gl, zq(x, u, -34.0, -24.0, 1.7), zq(x, u, -34.0, -29.5, 3.2))
WEG(gl, py([(-14.0, 186.0), (14.0, 186.0), (14.0, 205.0), (0.0, 219.0), (-14.0, 205.0)], -34.0, -24.0))    # Kabel- und Montagefenster
# Schalter: Rolle unter dem Stift, am Ende 3,2 mm gedrückt; Gehäuse nach innen, aussen auf der Platte
X_ROL5 = R_STIFT * math.sin(_w)
U_KANTE5 = U5 + R_STIFT * math.cos(_w) - D_STIFT / 2 - (10.0 - 3.2)
SW5 = dict(x=(X_ROL5 + 0.6 - 19.9, X_ROL5 + 0.6), u=(U_KANTE5 - 9.5, U_KANTE5), y=(-39.4, -33.0))
SW5_L = [(SW5["x"][1] - d, U_KANTE5 - 3.1) for d in (5.1, 14.6)]
for x, u in SW5_L:
    WEG(gl, zq(x, u, -34.0, -26.6, 0.85))
WEG(gl, qu(18.0, 21.0, -34.0, -24.0, 196.0, 197.6), qu(18.0, 21.0, -34.0, -24.0, 202.0, 203.6))      # Kabelbinder Schalterkabel
# ---------------- Räder, Lasche, Kleinteile
r60, _r60 = rad_q((0.0, U5), *Y5_3M, 60, 3.0, 0.381, 1.17, 0.95)
# kein Bord: innen führt der Bord am Doppelrad, aussen die Lasche
VER(r60, zq(0, U5, 33.2, Y5_3M[0], 13.0), zq(0, U5, Y_LG, 33.3, 12.0))
WEG(r60, sechskegel(SK_X, Y_LG - 0.4, 45.8), zq(0, U5, 45.0, 54.0, 2.7), zq(0, U5, 55.5, 67.0, 7.05))
WEG(r60, tbm.createCylinderOrCone(P(0, 53.9, Z0 + U5), 2.7 * MM, P(0, 55.51, Z0 + U5), 7.05 * MM))
# V-Rille 45° in der Bettseite: der Aussenring des Laschenlagers (r 13,5..16) läuft frei, ohne Decke im Druck
_rn = tbm.createCylinderOrCone(P(0, 65.6, Z0 + U5), 17.6 * MM, P(0, 62.9, Z0 + U5), 14.9 * MM)
WEG(_rn, tbm.createCylinderOrCone(P(0, 65.7, Z0 + U5), 11.8 * MM, P(0, 62.8, Z0 + U5), 14.7 * MM))
WEG(r60, _rn)
d80, _r80 = rad_q(ZW5, *Y5_GT, 80, 2.0, 0.254, 0.75, 0.6)
z16, _r16 = rad_q(ZW5, *Y5_3M, 16, 3.0, 0.381, 1.17, 0.95)
Y0D = Y5_GT[0] - 1.7
VER(d80, zq(*ZW5, Y0D, Y5_GT[0] + 0.01, _r80 + 1.5), z16, zq(*ZW5, Y5_GT[1] - 0.01, Y5_3M[0] + 0.01, _r16 + 1.5))
WEG(d80, zq(*ZW5, Y0D - 1, Y0D + 10.0, 8.1), zq(*ZW5, Y0D + 9.99, Y0D + 10.5, 6.6),
    tbm.createCylinderOrCone(P(ZW5[0], Y0D + 10.49, Z0 + ZW5[1]), 6.6 * MM, P(ZW5[0], Y0D + 12.9, Z0 + ZW5[1]), 4.2 * MM),
    zq(*ZW5, Y0D, 67.0, 4.2), zq(*ZW5, Y5_3M[1] - 10.0, 67.0, 5.05))
R_LR = 12.6
la = huelle_y(kr((0.0, U5), 20.0, 32) + kr(BU5, R_LR, 32), *YL5)
VER(la, huelle_y(kr(BU5, R_LR, 32) + [(22.8, 178.5), (34.0, 178.5), (34.0, 196.2), (22.8, 196.2)], *YL5))
VER(la, qu(22.8, 34.0, 33.0, YL5[0] + 1.0, 178.5, 196.2))
WEG(la, zq(0, U5, 65.0, 72.5, 16.1), zq(0, U5, 65.0, 78.0, 14.0), zq(*BU5, 65.0, 78.0, R_BU + 0.05), zq(*BU5, 65.0, 68.0, 8.3))
for x, u in LF5:
    WEG(la, zq(x, u, 32.0, 78.0, 1.7), zq(x, u, 38.0, 78.0, 3.1), tbm.createCylinderOrCone(P(x, 36.6, Z0 + u), 1.7 * MM, P(x, 38.01, Z0 + u), 3.1 * MM))
W_MS = math.radians(-20.0)                             # Madenschraube von aussen, frei zugänglich
_dm = (math.cos(W_MS), math.sin(W_MS))
WEG(la, tbm.createCylinderOrCone(P(BU5[0] + 5.0 * _dm[0], 72.2, Z0 + BU5[1] + 5.0 * _dm[1]), 2.0 * MM, P(BU5[0] + 14.0 * _dm[0], 72.2, Z0 + BU5[1] + 14.0 * _dm[1]), 2.0 * MM))
za = zq(0, U5, 65.6, 72.6, 9.98)
VER(za, zq(0, U5, 72.5, 76.0, 12.0), zq(0, U5, 56.0, 65.7, 7.0))
WEG(za, zq(0, U5, 55.0, 77.0, 2.7), zq(0, U5, 72.0, 77.0, 4.8))


bu1 = zq(*BU5, 25.2, 33.1, R_BU)                         # innen: Bund liegt aussen auf der Gabel, Nase Ø 10 am Innenring des 688
_bk = tbm.createCylinderOrCone(P(ZW5[0], 33.5, Z0 + ZW5[1]), 8.0 * MM, P(ZW5[0], 36.1, Z0 + ZW5[1]), 5.0 * MM)
VER(_bk, zq(*ZW5, 33.0, 33.51, 8.0))
tbm.booleanOperation(_bk, zq(*BU5, 32.0, 37.0, 7.4), INTER)                    # Kegel läuft bis zum Bundrand, kein Absatz im Druck
VER(bu1, _bk)
WEG(bu1, d_loch(ZW5, 24.0, 37.0, 4.05))
bu2 = zq(*BU5, 66.2, 67.9, 8.0)                          # aussen: Bund in der Lasche, davor die Anlaufscheibe
VER(bu2, zq(*BU5, 67.8, 76.3, R_BU))
WEG(bu2, d_loch(ZW5, 65.0, 78.0, 4.05))
sl = zq(*ZW5, 77.0, 89.0, 8.0)                           # Schlüssel zum Spannen
VER(sl, qu(ZW5[0] - 20.0, ZW5[0] + 20.0, 81.0, 89.0, ZW5[1] - 4.0, ZW5[1] + 4.0))
WEG(sl, d_loch(ZW5, 76.0, 81.0, 4.15))
na = _nk(17.7, 24.6, 4.0, 174.0, 178.0)
VER(na, nase)
VER(na, _nk(20.5, 24.6, 3.8, 173.1, 174.5))            # breiter Fuss über dem Pendel (Gutachten J4 R1 Nr. 1)
WEG(na, _nk(24.6, 27.0, 6.0, 168.0, 178.0))            # aussen eben: Druckfläche
WEG(na, zyl_u(*_nq(21.0, 0), 173.9, 179.0, 1.25))     # M3 x 6 Senkkopf von vorn, schneidet sich ins PLA, endet über dem Nasenfuss
T5 = {"Gabel_J5_R": (gr, -90), "Gabel_J5_L": (gl, 90), "Rad_J5_Z60": (r60, -90), "Doppelrad_J5": (d80, 90), "Lasche_J5": (la, -90),
      "Zapfen_J5": (za, -90), "Buchse_J5_innen": (bu1, -90), "Buchse_J5_aussen": (bu2, 90), "Schluessel_J5": (sl, -90), "Nase_J4": (na, 0)}
# Nase liegend drucken (Aussenfläche r 24,6 unten): die Biegung läuft dann in den Schichten
_nm = adsk.core.Matrix3D.create()
_nm.setToRotation(math.radians(90), V(-math.sin(_nw), math.cos(_nw), 0), P(0, 0, 0))
NASE_LIEGEND = tbm.copy(na)
tbm.transform(NASE_LIEGEND, _nm)


def ring_q(c, y0, y1, ra, ri):
    k = zq(*c, y0, y1, ra)
    WEG(k, zq(*c, y0 - 1, y1 + 1, ri))
    return k


def riemen5(a, ra, b, rb, y0, y1, t):
    k = huelle_y(kr(a, ra + t, 48) + kr(b, rb + t, 48), y0, y1)
    WEG(k, huelle_y(kr(a, ra + 0.05, 48) + kr(b, rb + 0.05, 48), y0 - 1, y1 + 1))
    return k


K5 = {"Motor_J5": qu(M5[0] - 21.15, M5[0] + 21.15, -9.0, 25.0, M5[1] - 21.15, M5[1] + 21.15), "Motorbund_J5": zq(*M5, 25.0, 27.0, 11.0),
      "Ritzel_J5": zq(*M5, 34.0, 50.0, 5.9), "Lager_6804_R": ring_q((0, U5), Y_LG - 7.0, Y_LG, 16.0, 10.0), "Lager_6804_Lasche": ring_q((0, U5), 65.5, 72.5, 16.0, 10.0),
      "Lager_6806_L": ring_q((0, U5), -Y_LG, 7.0 - Y_LG, 21.0, 15.0), "Stange_J5": d_loch(ZW5, 26.0, 80.0, 4.0), "Anlaufscheibe_J5": ring_q(ZW5, 65.6, 66.1, 7.0, 4.1),
      "Riemen_J5_GT2": riemen5(M5, 4.84, ZW5, 25.21, *Y5_GT, 1.4), "Riemen_J5_3M": riemen5(ZW5, 7.26, (0.0, U5), 28.27, *Y5_3M, 2.2),
      "Schalter_KW11_J5": qu(*SW5["x"], *SW5["y"], *SW5["u"]), "Rolle_J5": zq(X_ROL5, U_KANTE5 + 10.0 - 2.35, -38.4, -34.0, 2.35)}
# Hand als Kontrollkörper (Zapfen R mit Sechskant, Zapfen L hohl für die Kabel, Anschlagstift M5), dreht mit J5
hz_r = zq(0, U5, 24.2, Y_LG, 9.98)
WEG(hz_r, zq(0, U5, 20.0, 60.0, 2.7))
WEG(hz_r, zq(0, U5, Y_LG - 1.2, 33.0, 12.0), zq(0, U5, 23.0, 23.4, 12.0))         # Luft zum Rad: zuerst trägt der Kegel
VER(hz_r, sechskegel(SK_X - 0.02 + 1.6 * math.tan(math.radians(SK_W)), Y_LG - 1.2, 45.0))
WEG(hz_r, zq(0, U5, 20.0, 60.0, 2.7))
hz_l = zq(0, U5, -34.0, -24.2, 14.98)
WEG(hz_l, zq(0, U5, -40.0, -20.0, 9.0))
H5 = {"Handzapfen_R": hz_r, "Handzapfen_L": hz_l, "Anschlagstift": zq(0, U5 + R_STIFT, -39.0, -24.6, D_STIFT / 2),
      "Handkoerper": _eins(zq(0, U5, -24.2, 23.4, 17.0), qu(-20, 20, -24.2, 23.4, U5, U5 + 45)), "Flansch_Wechsler": zyl_u(0, 0, U5 + 45, U5 + 76.4, 35.0)}

# ---------------- Prüfungen
SCHNITT_FEHLER.clear()
_paar5 = lambda a, b: any("Riemen" in x for x in (a, b)) and any(x.startswith(("Rad_", "Doppelrad", "Ritzel")) for x in (a, b)) or {a, b} == {
    "Schalter_KW11_J5", "Rolle_J5"} or {a, b} == {"Doppelrad_J5", "Stange_J5"} or "Schluessel_J5" in (a, b)
alle5 = [(n, k) for n, (k, _r) in T5.items()] + list(K5.items())
INNEN_V = {}
for i, (a, ka) in enumerate(alle5):
    for b, kb in alle5[i + 1:]:
        if ka.boundingBox.intersects(kb.boundingBox) and not _paar5(a, b):
            v = _schnitt(ka, kb, (a, b))
            if v > 0.5:
                INNEN_V[a + " / " + b] = round(v, 1)
# Hand: Nullage gegen alles (Zapfen in Lagern und Rad), dann Schwenk
NULL_V = {n + " / " + f: round(v, 1) for n, k in H5.items() for f, g in alle5 if k.boundingBox.intersects(g.boundingBox) for v in (_schnitt(k, g, (n, f)),) if v > 0.5}
SCHWENK_V = {}
for n, k in {**{n: H5[n] for n in ("Anschlagstift", "Handkoerper", "Flansch_Wechsler")}, **KAMERA5}.items():
    for vz in (1, -1):
        for w in (*range(0, 100, 10), 100, 104, 106, 108, 110, 110.5, 111, 111.3, 111.8, 112.5, 114, 116):
            m = adsk.core.Matrix3D.create()
            m.setToRotation(math.radians(vz * w), V(0, 1, 0), P(0, 0, Z0 + U5))
            q = tbm.copy(k)
            tbm.transform(q, m)
            for f, g in alle5:
                if f != "Schluessel_J5" and q.boundingBox.intersects(g.boundingBox) and _schnitt(q, g, (n, f)) > 0.3:
                    SCHWENK_V.setdefault((n, f, vz), w)
# J4-Drehung gegen das feste Gehäuse samt Bock, Schalter, Exzenter
DREH_V = {}
_fest4 = [(n, G4[n][0]) for n in ("Gehaeuse_J4_oben", "Gehaeuse_J4_unten", "Exzenter_J4_oben_Kontrolle", "Anschlagbock_J4")] + [
    (n, KAUF[n]) for n in ("Endschalter_KW11", "Kopf_M2_0", "Kopf_M2_1", "Rolle_KW11", "Lager_6808_B")] + [("Exzenterkoepfe", _festB["exz_kopf"])]
for n in ("Gabel_J5_R", "Gabel_J5_L", "Nase_J4", "Doppelrad_J5", "Lasche_J5"):
    for w in range(0, 360, 10):
        q = dreh_u(T5[n][0], w)
        for f, g in _fest4:
            if q.boundingBox.intersects(g.boundingBox) and _schnitt(q, g, (n, f)) > 0.3:
                DREH_V.setdefault(n + " / " + f, []).append(w)
# Montage: Motor gerade von links (y-) einschieben, solange Gabel L fehlt; Werkzeugzugang zu jeder Schraube im fertigen Zustand
EINBAU_V, ZUGANG_V = {}, {}
_mo = zq(*M5, 26.9, 49.0, 2.5)
VER(_mo, tbm.copy(K5["Motorbund_J5"]), tbm.copy(K5["Motor_J5"]))
for dy in range(0, 80, 2):
    m = adsk.core.Matrix3D.create()
    m.translation = V(0, -dy * MM, 0)
    q = tbm.copy(_mo)
    tbm.transform(q, m)
    if _schnitt(q, gr, "Einbau") > 0.3:
        EINBAU_V[dy] = round(_schnitt(q, gr, "Einbau"), 1)
_wz = {"Motor%d" % i: zq(*p, 29.6, 110.0, 2.9) for i, p in enumerate(MS5)}
_wz.update({"Lasche%d" % i: zq(*p, 38.1, 110.0, 2.9) for i, p in enumerate(LF5)})
_wz.update({"GabelL%d" % i: zq(*p, -110.0, -29.6, 2.9) for i, p in enumerate(SL5)})
_wz["M5"] = zq(0, U5, 72.1, 110.0, 4.4)
_wz["Made"] = tbm.createCylinderOrCone(P(BU5[0] + 7.0 * _dm[0], 72.2, Z0 + BU5[1] + 7.0 * _dm[1]), 1.4 * MM, P(BU5[0] + 70.0 * _dm[0], 72.2, Z0 + BU5[1] + 70.0 * _dm[1]), 1.4 * MM)
for n, k in _wz.items():
    for f, g in alle5:
        if f != "Schluessel_J5" and k.boundingBox.intersects(g.boundingBox) and _schnitt(k, g, (n, f)) > 0.3:
            ZUGANG_V.setdefault(n, []).append(f)
# Verbindung zum Rad J4 und Nase gegen Pendel
RAD_V = {n: round(_schnitt(T5[n][0], rad, n), 1) for n in ("Gabel_J5_R", "Nase_J4")}
LOCH_V = {}


def _loch(name, k, pt, r0, soll, quer=None):                      # pt(a, r) -> Punkt; r0 Lochradius
    frei = PUNKT(k, *pt(0.0, 0.0))
    r = r0 + 0.2
    ww = [a * math.pi / 12 for a in range(24)] if quer is None else [quer, quer + math.pi]
    while r < r0 + 9 and not any(PUNKT(k, *pt(a, r)) for a in ww):
        r += 0.1
    LOCH_V[name] = (frei, round(r - r0, 1), r - r0 >= soll - 0.05)


for i, (x, u) in enumerate(SL5):
    _loch("Einsatz_L%d" % i, gr, lambda a, r, x=x, u=u: (x + r * math.cos(a), -22.0, Z0 + u + r * math.sin(a)), 2.0, 3.5)
    _loch("Platte_L%d" % i, gl, lambda a, r, x=x, u=u: (x + r * math.cos(a), -27.0, Z0 + u + r * math.sin(a)), 1.7, 3.5)
for i, p in enumerate(FL_S):
    _loch("Flansch%d" % i, gr, lambda a, r, p=p: (p[0] + r * math.cos(a), p[1] + r * math.sin(a), Z0 + 176.5), 1.7, 3.5)
for i, p in enumerate(MS5):
    _loch("Motor%d" % i, gr, lambda a, r, p=p: (p[0] + r * math.cos(a), 27.5, Z0 + p[1] + r * math.sin(a)), 1.7, 3.5, math.atan2(eM[1], eM[0]) + math.pi / 2)
for i, p in enumerate(SW5_L):
    _loch("KW11_%d" % i, gl, lambda a, r, p=p: (p[0] + r * math.cos(a), -30.0, Z0 + p[1] + r * math.sin(a)), 0.85, 3.5)
_loch("Buchse_R", gr, lambda a, r: (BU5[0] + r * math.cos(a), 28.0, Z0 + BU5[1] + r * math.sin(a)), R_BU + 0.05, 1.5)      # nur zum Werkzeugflansch hin dünner, sonst 3,6
_loch("Lager_R", gr, lambda a, r: (r * math.cos(a), 28.0, Z0 + U5 + r * math.sin(a)), 16.1, 3.5)
# Einsatz der Madenschraube: 2,3 mm bis zur Aussenfläche. Ausnahme zu 3,5 mm: Die Schraube wird nur leicht angezogen (Haltemoment ca. 0,1 Nm nötig)
_loch("Made", la, lambda a, r: (BU5[0] + 9.8 * _dm[0] - r * math.cos(a) * _dm[1], 72.2 + r * math.sin(a), Z0 + BU5[1] + 9.8 * _dm[1] + r * math.cos(a) * _dm[0]), 2.0, 2.2)
exec(open(r"C:\Claude\KI-Integrierter Roboter\cad\skripte\schalen_magnete.py", encoding="utf-8").read())
for n in ("Gabel_J5_R", "Gabel_J5_L", "Lasche_J5"):
    magnettaschen(n, T5[n][0])                     # Halt der Schalen (22.12.2026)
# ---------------- Ablegen und STL
for i in range(OA.occurrences.count - 1, -1, -1):
    if OA.occurrences.item(i).component.name == "Unterarm_vorn_J5":
        OA.occurrences.item(i).deleteMe()
UV5 = komp_dreh(OA, "Unterarm_vorn_J5", 0.0, *J3C)
for n, (k, _r) in T5.items():
    ablegen(UV5, n, tbm.copy(k), "Weiss" if "Gabel" in n else "Anthrazit")
for n, k in {**K5, "Handzapfen_R": hz_r, "Handzapfen_L": hz_l, "Anschlagstift": H5["Anschlagstift"]}.items():
    ablegen(UV5, n, tbm.copy(k), "Motor" if "Motor" in n else "Stahl")
einfuegen()
for i in range(root.occurrences.count - 1, -1, -1):
    if root.occurrences.item(i).component.name == "_STL_Unterarm_J5":
        root.occurrences.item(i).deleteMe()
_o5 = root.occurrences.addNewComponent(adsk.core.Matrix3D.create())
_o5.component.name = "_STL_Unterarm_J5"
_z_alt, ZIEL_UF = ZIEL_UF, os.path.join(os.path.dirname(ZIEL_UF.rstrip("/\\")), "Unterarm_J5")
os.makedirs(ZIEL_UF, exist_ok=True)
stl_ablage(_o5, {**T5, "Nase_J4": (NASE_LIEGEND, 0)})
ZIEL_UF = _z_alt
ERGEBNIS_V5 = {"innen": INNEN_V, "hand_null": NULL_V, "schwenk": {" / ".join(map(str, k)): w for k, w in SCHWENK_V.items()}, "dreh_J4": DREH_V, "rad": RAD_V, "einbau": EINBAU_V, "zugang": ZUGANG_V,
               "loecher": LOCH_V, "fehler": list(SCHNITT_FEHLER), "teile": {n: (k.lumps.count, round(k.volume * 1.24)) for n, (k, _r) in T5.items()}}
