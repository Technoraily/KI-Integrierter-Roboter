"""Hand J6, Teil 1: Handkörper und Antrieb - ECHTE TEILE (22.12.2026). Nach hand_j6_bauraum.py im selben Namensraum.

w = mm vor der J5-Achse, x- = oben (Motor), x+ = unten. Der drehende Kopf mit Riegel, Kontakten und Waage folgt als Teil 2.
Teile (Drucklage):
  Handkoerper     Block um J5 mit Kegelsechskant zum Rad J5 (links y- unten), Platz für Klemmring und Kabel, M5-Mutter innen
  Handzapfen_L    Zapfen für das Lager 6806 mit Kabelloch Ø 15 (Flansch unten), 4 x M3 x 16 Senkkopf
  Lagerkopf_J6    trägt 2 x 6803 und den Motor (vorn unten, 2 Schrauben), 4 x M3 x 10 an den Handkörper; Anschlagschraube J5 M5
  Rad_J6_Z80      GT2 Z80 mit Hohlwelle Ø 17/12 (vorn unten), 5 Einsätze für den Kopf
  Haltering_J6    hält den Aussenring des hinteren Lagers, geklemmt zwischen Lagerkopf und Handkörper
  Klemmring_J6, Distanzhuelse_J6   halten die Innenringe auf der Hohlwelle (2 Madenschrauben M3 x 6)
"""
Y_H, Y_HL, W_T = 23.4, 22.6, 24.0                                  # halbe Breite, Trennebene Handkörper / Lagerkopf
XO, XU = -17.3, 18.5                                   # Block oben (Motor J6 davor) und unten
kon = lambda w0, r0, w1, r1, x=0.0, y=0.0: tbm.createCylinderOrCone(P(x, y, Z0 + U5 + w0), r0 * MM, P(x, y, Z0 + U5 + w1), r1 * MM)
S_HK = [(-12.8, -18.6), (-12.8, 18.6), (14.0, -18.6), (14.0, 18.6)]
# Handkörper
hk = zq(0, U5, -Y_HL, Y_H, 17.0)
VER(hk, hq(XO, XU, -Y_HL, Y_H, 0.0, W_T))
VER(hk, zq(0, U5, Y_H - 0.1, Y_LG - 1.2, 9.96), sechskegel(SK_X - 0.02 + 1.6 * math.tan(math.radians(SK_W)), Y_LG - 1.2, 45.0))
VER(hk, zq(0, U5, Y_H - 0.1, Y_H + 0.9, 11.8))          # Bund: stützt nur den Innenring des 6804
WEG(hk, hu(0, 0, 12.5, W_T + 1, 14.8), hp([(-10.47, 10.47), (10.47, 10.47), (4.2, 16.74), (-4.2, 16.74)], 12.5, W_T + 1), kon(4.0, 7.0, 12.51, 14.8), hu(0, 0, -3.0, 6.0, 7.0), hu(0, 0, W_T - 1.1, W_T + 1, 16.1))
WEG(hk, zq(0, U5, -Y_H - 1, 9.0, 7.5), zq(0, U5, 37.4, 60.0, 2.7))
_mu = py([(8.2 / math.sqrt(3) * math.cos(math.radians(60 * i)), U5 + 8.2 / math.sqrt(3) * math.sin(math.radians(60 * i))) for i in range(6)], 5.0, 37.0)
WEG(hk, _mu, tbm.createCylinderOrCone(P(0, 8.99, Z0 + U5), 7.5 * MM, P(0, 13.0, Z0 + U5), 3.5 * MM))                                            # Mutter trägt plan; 0,4 mm Haut (Brücke 8 mm) nach dem Druck durchstechen
S_ZL = [(10.9 * math.cos(math.radians(a)), 10.9 * math.sin(math.radians(a))) for a in (45, 135, 225, 315)]
for x, w in S_ZL:
    WEG(hk, zq(x, U5 + w, -Y_H - 1, -Y_HL + 6.5, 2.0))
for x, y in S_HK:
    WEG(hk, hu(x, y, W_T - 6.5, W_T + 1, 2.0))
WEG(hk, zq(0, U5 + 18.5, -40.0, 40.0, 1.9))            # Zugang zu den 2 Madenschrauben des Klemmrings
# Zapfen links
zl = zq(0, U5, -34.0, -Y_HL, 14.96)
VER(zl, zq(0, U5, -24.2, -Y_HL, 16.8))
WEG(zl, zq(0, U5, -35.0, -20.0, 7.5))
for x, w in S_ZL:
    WEG(zl, zq(x, U5 + w, -35.0, -20.0, 1.7), tbm.createCylinderOrCone(P(x, -34.1, Z0 + U5 + w), 3.1 * MM, P(x, -32.7, Z0 + U5 + w), 1.7 * MM))
WEG(zl, hq(-1.4, 1.4, -35.0, -28.0, 10.3, 12.1), hq(-1.4, 1.4, -30.2, -28.0, 5.0, 12.1))      # Kabelbinder 2,5: zweite Zugentlastung
# Lagerkopf
W_P = (W_MF, 53.0)
lk = hq(XO, XU, -Y_H, Y_H, W_T, W_P[1])
VER(lk, hq(-C_J6 - 21.2, XO + 1.0, -Y_H, Y_H, *W_P))
WEG(lk, hu(0, 0, W_T - 1, 51.4, 13.1), hu(0, 0, W_T - 1, 25.2, 16.1), hu(0, 0, 51.0, 54.0, 11.2))
for x, y in S_HK:
    WEG(lk, hu(x, y, W_T - 1, 54.0, 1.7), hu(x, y, 31.0, 54.0, 3.1), kon(29.6, 1.7, 31.01, 3.1, x, y))
SL6 = (-1.2, 1.5)                                      # Motorweg: 1,2 zur Achse, 1,5 davon weg
for r_, w0_, w1_ in ((11.3, 47.0, 54.0),):
    WEG(lk, hp(kr((-C_J6 + 1.2, 0.0), r_, 48) + kr((-C_J6 - 1.5, 0.0), r_, 48), w0_, w1_))
S_M6 = [(-C_J6 - 13.0, b * 13.0) for b in (-1, 1)]     # nur die 2 äusseren: die inneren lägen unter dem Rad (Spannen)
for x, y in S_M6:
    WEG(lk, hp(kr((x + 1.2, y), 1.7, 24) + kr((x - 1.5, y), 1.7, 24), 47.0, 54.0), hp(kr((x + 1.2, y), 3.1, 24) + kr((x - 1.5, y), 3.1, 24), 51.0, 54.0))
WEG(lk, zq(0, U5 + R_STIFT, -Y_H - 1, -14.6, 2.15))    # M5 x 25 schneidet sich ins PLA: Anschlag J5
S_BL = [(-44.0, 20.5), (-44.0, -20.5)]                  # M3 x 16 durch Riemenschutz und Platte in die Motorblende
for x, y in S_BL:
    WEG(lk, hu(x, y, 47.0, 54.0, 1.7))
S_KH = [(-5.0, 43.0), (5.5, 43.0)]                      # Halter für den Schalter J6 (2 Einsätze von der Seite)
for x, w in S_KH:
    WEG(lk, zq(x, U5 + w, Y_H - 6.0, Y_H + 1, 2.0))
WEG(hk, tbm.createCylinderOrCone(P(XO - 1, 0, Z0 + U5 + 11.0), 4.0 * MM, P(-5.0, 0, Z0 + U5 + 11.0), 4.0 * MM))   # Motorkabel in den Kabelraum
# Motorblende: Rahmen um den Motor, hinten offen (Wärme, Schwenk J5)
mb = hq(-C_J6 - 21.2, XO - 0.6, -Y_H, Y_H, 27.0, W_MF - 0.1)
WEG(mb, hq(-C_J6 - 19.4, XO + 1.0, -17.9, 17.9, 20.0, W_MF + 1))
for s in (-1, 1):                                       # hinten schräg auslaufend
    WEG(mb, pyz([(s * 23.5, U5 + 26.0), (s * 23.5, U5 + 35.0), (s * 19.6, U5 + 26.0)], -70.0, 0.0))
for x, y in S_BL:
    WEG(mb, hu(x, y, W_MF - 11.0, W_MF + 1, 1.3))      # M3 schneidet sich ins PLA
# Riemenschutz: U-Wand vor dem Ritzel
rs = hq(-C_J6 - 21.2, -38.5, -Y_H, Y_H, W_P[1], 63.4)
WEG(rs, hq(-C_J6 - 19.2, -38.0, -Y_H + 2.0, Y_H - 2.0, W_P[1] + 2.0, 65.0), hq(-54.6, -38.0, -16.8, 16.8, 52.0, 65.0), hq(-48.5, -38.0, -24.0, 24.0, W_P[1] + 2.0, 65.0))
for x, y in S_BL:
    WEG(rs, hu(x, y, 52.0, 56.0, 1.7), hu(x, y, W_P[1] + 2.0, 65.0, 3.3))
# Halter und Schalter KW11 für den Nullpunkt J6, Nocken sitzt hinten am Kopf
hs = py([(x, U5 + w) for x, w in ((-20.5, 53.7), (9.0, 53.7), (9.0, 43.0), (6.0, 39.5), (-9.0, 39.5), (-20.5, 47.0))], Y_H, Y_H + 3.0)
W_KS = 54.8                                             # Oberkante Schalter; Nocken drückt die Rolle 3,2 mm
for x, w in S_KH:
    WEG(hs, zq(x, U5 + w, 20.0, 30.0, 1.7), tbm.createCylinderOrCone(P(x, Y_H + 1.6, Z0 + U5 + w), 1.7 * MM, P(x, Y_H + 3.05, Z0 + U5 + w), 3.15 * MM))   # Senkkopf, der Schalter liegt darüber
for x in (-4.5, -14.0):
    WEG(hs, zq(x, U5 + W_KS - 3.1, 20.0, 30.0, 0.85))
    WEG(lk, hq(x - 1.3, x + 1.3, Y_H - 1.8, Y_H + 1, W_KS - 4.4, 54.0))      # Platz für die Schraubenspitze
# Rad J6 mit Hohlwelle
W_R = (54.0, 62.0)
_ra6 = 80 * 2.0 / math.pi / 2 - 0.254
r80 = hu(0, 0, W_R[0], W_R[1] - 0.8, _ra6)
for i in range(80):
    a_ = 2 * math.pi * i / 80
    WEG(r80, hu((_ra6 - 0.15) * math.cos(a_), (_ra6 - 0.15) * math.sin(a_), W_R[0] - 1, W_R[1], 0.6))
VER(r80, hu(0, 0, W_R[1] - 0.81, W_R[1] + 0.4, _ra6 + 1.5), hu(0, 0, 51.4, W_R[0] + 0.1, 10.0), hu(0, 0, 14.5, 52.0, 8.46))
WEG(r80, hu(0, 0, 13.0, 66.0, 6.0))
S_KO = [(4.0, 19.8), (-7.0, 18.5), (-16.5, 12.0), (-16.5, -12.0), (2.0, -18.5)]          # wie S_K6 im Kopf (rechts liegt der Servo)
for x, y in S_KO:
    WEG(r80, hu(x, y, W_R[1] - 6.1, 66.0, 2.0))
# Klemmring, Distanzhülse
km = hu(0, 0, 14.5, 22.5, 14.2)
VER(km, hu(0, 0, 22.4, 26.1, 10.0))
WEG(km, hu(0, 0, 13.0, 27.0, 8.56))
_quer = lambda r, a, b: tbm.createCylinderOrCone(P(0, a, Z0 + U5 + 18.5), r * MM, P(0, b, Z0 + U5 + 18.5), r * MM)
WEG(km, _quer(2.0, -15.0, 15.0))                       # 2 M3-Einsätze, Madenschrauben M3 x 6 greifen in die Löcher der Hohlwelle
WEG(r80, _quer(1.6, -12.0, 12.0))
hr = hu(0, 0, W_T - 1.0, 25.1, 16.0)
VER(hr, hu(0, 0, 25.0, 26.05, 12.96))
WEG(hr, hu(0, 0, 22.0, 27.0, 11.0))
WEG(r80, hq(5.0, 8.8, -4.5, 4.5, 60.8, 63.0))          # Platz für den Kabelbinder am Kopfdeckel
dh = hu(0, 0, 31.1, 46.4, 10.2)
WEG(dh, hu(0, 0, 30.0, 47.0, 8.6))
T6 = {"Handkoerper": (hk, 90), "Handzapfen_L": (zl, -90), "Lagerkopf_J6": (lk, 180), "Rad_J6_Z80": (r80, 180), "Klemmring_J6": (km, 0), "Distanzhuelse_J6": (dh, 0), "Haltering_J6": (hr, 0), "Motorblende_J6": (mb, 180), "Riemenschutz_J6": (rs, 0), "Halter_KW11_J6": (hs, 90)}


def ring_w(w0, w1, ra, ri):
    k = hu(0, 0, w0, w1, ra)
    WEG(k, hu(0, 0, w0 - 1, w1 + 1, ri))
    return k


K6 = {"Motor_J6": tbm.copy(B6["Motor_J6"]), "Bund_J6": hu(-C_J6, 0, W_MF, W_MF + 2.0, 11.0), "Ritzel_J6": hu(-C_J6, 0, 50.3, 63.3, 5.9),
      "Lager_6803_h": ring_w(26.1, 31.1, 13.0, 8.5), "Lager_6803_v": ring_w(46.4, 51.4, 13.0, 8.5), "Anschlag_M5": zq(0, U5 + R_STIFT, -39.0, -Y_H, 2.5),
      "Schalter_J6": hq(-19.3, 0.6, Y_H + 3.0, Y_H + 9.4, W_KS - 9.5, W_KS), "Rolle_J6": zq(0, U5 + W_KS + 6.8 - 2.35, 28.0, 31.2, 2.35)}
SCHNITT_FEHLER.clear()
alle6 = [(n, k) for n, (k, _r) in T6.items()] + list(K6.items())
INNEN_H = {}
for i, (a, ka) in enumerate(alle6):
    for b, kb in alle6[i + 1:]:
        if ka.boundingBox.intersects(kb.boundingBox):
            v = _schnitt(ka, kb, (a, b))
            if v > 0.5:
                INNEN_H[a + " / " + b] = round(v, 1)
fest6 = [(n, k) for n, (k, _r) in T5.items() if n not in ("Schluessel_J5", "Nase_J4", "Rad_J5_Z60", "Zapfen_J5")]      # die letzten zwei drehen mit + list(K5.items())
SCHWENK_H = {}
for n, k in {**{n: v[0] for n, v in T6.items() if n in ("Handkoerper", "Handzapfen_L", "Lagerkopf_J6", "Rad_J6_Z80", "Motorblende_J6", "Riemenschutz_J6", "Halter_KW11_J6")}, "Motor_J6": K6["Motor_J6"], "Schalter_J6": K6["Schalter_J6"], "Ritzel_J6": K6["Ritzel_J6"], "Anschlag_M5": K6["Anschlag_M5"]}.items():
    for vz in (1, -1):
        for g in (0, 30, 60, 80, 84, 85, 86, 87, 88, 89, 90, 100, 108, 110, 111, 111.4, 112):
            m = adsk.core.Matrix3D.create()
            m.setToRotation(math.radians(vz * g), V(0, 1, 0), P(0, 0, Z0 + U5))
            q = tbm.copy(k)
            tbm.transform(q, m)
            tr = [f for f, b in fest6 if q.boundingBox.intersects(b.boundingBox) and _schnitt(q, b, (n, f)) > 0.5]
            if tr:
                SCHWENK_H[n + " %d" % (vz * g)] = tr[:3]
                break
for i in range(OA.occurrences.count - 1, -1, -1):
    if OA.occurrences.item(i).component.name in ("Hand_J6", "Hand_J6_Bauraum"):
        OA.occurrences.item(i).deleteMe()
UH6 = komp_dreh(OA, "Hand_J6", 0.0, *J3C)
for n, (k, _r) in T6.items():
    ablegen(UH6, n, tbm.copy(k), "Weiss" if n in ("Handkoerper", "Lagerkopf_J6", "Motorblende_J6") else "Rot" if n == "Riemenschutz_J6" else "Anthrazit")
for n, k in K6.items():
    ablegen(UH6, n, tbm.copy(k), "Motor" if "Motor" in n else "Stahl")
einfuegen()
for i in range(root.occurrences.count - 1, -1, -1):
    if root.occurrences.item(i).component.name == "_STL_Hand_J6":
        root.occurrences.item(i).deleteMe()
_o6 = root.occurrences.addNewComponent(adsk.core.Matrix3D.create())
_o6.component.name = "_STL_Hand_J6"
_z_alt, ZIEL_UF = ZIEL_UF, os.path.join(os.path.dirname(ZIEL_UF.rstrip("/\\")), "Hand_J6")
os.makedirs(ZIEL_UF, exist_ok=True)
stl_ablage(_o6, T6)
ZIEL_UF = _z_alt
ERGEBNIS_H6 = {"innen": INNEN_H, "schwenk": SCHWENK_H, "fehler": list(SCHNITT_FEHLER), "teile": {n: (k.lumps.count, round(k.volume * 1.24)) for n, (k, _r) in T6.items()}}
