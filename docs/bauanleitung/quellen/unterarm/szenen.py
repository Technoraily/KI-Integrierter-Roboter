"""Bauanleitung Unterarm: alle Koerper und die Bilder je Schritt (23.12.2026). Schreibt szenen.json + szenen.bin in den
uebergebenen Ordner; bilder.mjs rechnet daraus die JPG. Masse aus den Skripten unterarm_*.py (Namen gleich).

    python szenen.py <ordner> && node bilder.mjs <ordner> <zielordner> [Bilder, z.B. 16]
    Danach pruefen.py: Lage der Teile und Einschubwege.
"""
import json, math, sys
from netze import *

STL = os.path.join(WURZEL, "cad/export/stl")
grob = {}
for (g, _f), (namen, inseln) in grobe_koerper().items():
    if len(namen) == len(inseln):
        for n, k in zip(namen, inseln):
            grob.setdefault(n, k)
    else:
        for i, k in enumerate(inseln):
            grob["?%d_%d_%d" % (g, _f[0], i)] = k                 # nur ueber insel() benutzen
box_von = lambda k: (k.reshape(-1, 3).min(0), k.reshape(-1, 3).max(0))
Z0, U5 = 400.0, 255.0
K, FARBE = {}, {}
WEISS, SCHWARZ, ROT, STAHL, MOTOR, RIEMEN = "weiss", "schwarz", "rot", "stahl", "motor", "riemen"


def insel(lo, hi):
    """Koerper ohne eindeutigen Namen (im App-Modell zusammengewachsen): ueber seine Box suchen, nie ueber die Reihenfolge."""
    t = [k for k in grob.values() if np.abs(np.r_[box_von(k)] - np.r_[lo, hi]).max() < 0.3]
    assert len(t) == 1, (lo, hi, len(t))
    return t[0]


def dazu(name, T, farbe):
    K[name], FARBE[name] = np.asarray(T, float), farbe


def druckteil(name, datei, w, farbe, ziel=None, rz=0.0):
    """STL aus der Drucklage zurueckdrehen (im CAD um x um w Grad gedreht) und auf die Box am Einbauort legen."""
    T = lade_stl(os.path.join(STL, datei + ".stl"))
    a = math.radians(-w)
    T = T @ np.array([[1, 0, 0], [0, math.cos(a), -math.sin(a)], [0, math.sin(a), math.cos(a)]]).T
    a = math.radians(rz)
    T = T @ np.array([[math.cos(a), -math.sin(a), 0], [math.sin(a), math.cos(a), 0], [0, 0, 1]]).T
    lo, hi = box_von(T)
    zl, zh = box_von(grob[ziel]) if isinstance(ziel, str) else ziel
    zl, zh = np.array(zl, float), np.array(zh, float)
    assert np.abs((hi - lo) - (zh - zl)).max() < 1.2, (name, (hi - lo).round(1), (zh - zl).round(1))
    dazu(name, T + (zl + zh - lo - hi) / 2, farbe)


PH = 220.0
druckteil("Z72_J3", "Unterarm_J4/Z72_J3_mit_Kabeldose", -90, SCHWARZ, ([-61.98, -34.5, 338.02], [61.98, 14, 459.3]))
druckteil("Gelenkscheibe_J3_R", "Unterarm_J4/Gelenkscheibe_J3_R", 90, SCHWARZ, "Gelenkscheibe_J3_R")
druckteil("Seitenplatte_R", "Unterarm_J4/Seitenplatte_R", 90, WEISS, "Seitenplatte_R")
druckteil("Seitenplatte_L", "Unterarm_J4/Seitenplatte_L", -90, WEISS, "Seitenplatte_L")
druckteil("Gehaeuse_unten", "Unterarm_J4/Gehaeuse_J4_unten", 0, WEISS, "Body1")
druckteil("Gehaeuse_oben", "Unterarm_J4/Gehaeuse_J4_oben", 180, WEISS, "Gehaeuse_J4_oben")
druckteil("Rad_J4", "Unterarm_J4/Rad_J4_Z64", 0, SCHWARZ, "Rad_J4_Z64")
druckteil("Zapfen_J4", "Unterarm_J4/Zapfen_J4", 180, SCHWARZ, "Zapfen_J4")
druckteil("Exzenter_unten", "Unterarm_J4/Exzenter_J4", 0, SCHWARZ, "Exzenter_J4")
_lo, _hi = box_von(grob["Exzenter_J4"])
druckteil("Exzenter_oben", "Unterarm_J4/Exzenter_J4", 180, SCHWARZ, ([_lo[0], _lo[1], 560.2], [_hi[0], _hi[1], 572.0]))
druckteil("Pendel_J4", "Unterarm_J4/Pendel_J4", 0, ROT, "Pendel_J4", PH)
druckteil("Bock_J4", "Unterarm_J4/Anschlagbock_J4", 180, SCHWARZ, "Anschlagbock_J4", PH)
druckteil("Doppelrad_J4", "Saeule_J2/Doppelrad_GT2Z72_3MZ16", 0, WEISS, "Body18")
druckteil("Gabel_R", "Unterarm_J5/Gabel_J5_R", -90, WEISS, ([-34, -25, 574], [37.23, 33, 674.9]))
druckteil("Gabel_L", "Unterarm_J5/Gabel_J5_L", 90, WEISS, ([-34, -33, 577], [34, -25, 679.8]))
druckteil("Rad_J5", "Unterarm_J5/Rad_J5_Z60", -90, SCHWARZ, "Rad_J5_Z60")
druckteil("Doppelrad_J5", "Unterarm_J5/Doppelrad_J5", 90, SCHWARZ, "Doppelrad_J5")
druckteil("Lasche_J5", "Unterarm_J5/Lasche_J5", -90, SCHWARZ, "Lasche_J5")
druckteil("Zapfen_J5", "Unterarm_J5/Zapfen_J5", -90, SCHWARZ, "Zapfen_J5")
druckteil("Buchse_innen", "Unterarm_J5/Buchse_J5_innen", -90, SCHWARZ, "Buchse_J5_innen")
druckteil("Buchse_aussen", "Unterarm_J5/Buchse_J5_aussen", 90, SCHWARZ, "Buchse_J5_aussen")
druckteil("Schluessel_J5", "Unterarm_J5/Schluessel_J5", -90, ROT, ([27.99 - 20, 77, 625.06 - 8], [27.99 + 20, 89, 625.06 + 8]))
dazu("Nase_J4", grob["Nase_J4"], ROT)
druckteil("Innenrohr_J3", "Oberarm_J3/Innenrohr_J3", -90, WEISS, ([-5.8, -7, 394.2], [5.8, 26, 405.8]))
druckteil("Distanzring_J3", "Oberarm_J3/Distanzring_J3_2.0", -90, WEISS, ([-5.8, 33, 394.2], [5.8, 35, 405.8]))
druckteil("Platte_R", "Oberarm_J3/Platte_R_Oberarm", 90, WEISS, ([-92.8, 35.0, 229.7], [47.4, 54.2, 426.0]))
druckteil("Platte_L", "Oberarm_J3/Platte_L_Oberarm", -90, SCHWARZ, ([-41.4, -55.0, 229.7], [47.4, -35.0, 426.0]))

# ---------------------------------------------------------------- Kaufteile aus den Massen der Skripte
b_ = math.degrees(math.acos((43.3 ** 2 + 42.6 ** 2 - 51.3 ** 2) / (2 * 43.3 * 42.6)))
pol = lambda r, g: np.array([r * math.cos(math.radians(g)), r * math.sin(math.radians(g))])
M4, D4 = pol(42.6, 195 + b_ / 2), pol(43.3, 195 - b_ / 2)
ud4 = D4 / np.linalg.norm(D4)
DX = D4 + 1.2 * ud4                                          # Stange im Exzenter
uw4 = (M4 - D4) / np.linalg.norm(M4 - D4)
u = lambda x, y, h: (x, y, Z0 + h)
q = lambda x, h, y: (x, y, Z0 + h)                           # Teile quer: Ebene (x, u), Tiefe y
dazu("Lager_608_L", lager((0, -14, Z0), "y", 7, 11, 4), STAHL)
dazu("Lager_608_R", lager((0, 26, Z0), "y", 7, 11, 4), STAHL)
dazu("Lager_6806_A", lager(u(0, 0, 121.6), "z", 7, 21, 15), STAHL)
dazu("Lager_6808_B", lager(u(0, 0, 160.4), "z", 7, 26, 20), STAHL)
dazu("Motor_J4", motor(u(*M4, 120), "z", 40, 2, 24), MOTOR)
dazu("Ritzel_J4", np.concatenate([ring(u(*M4, 130.2), "z", 11, 6.1, 2.5), ring(u(*M4, 124.2), "z", 6, 8, 2.5), ring(u(*M4, 141.2), "z", 1, 8, 2.5)]), STAHL)
dazu("Stange_J4", zyl(u(*DX, 119), "z", 51, 4), STAHL)
dazu("Anlaufscheibe_J4", ring(u(*DX, 159.7), "z", 0.5, 7, 4), STAHL)
for i, h in enumerate((129.0, 134.0)):
    dazu("Lager_688_J4_%d" % i, lager(u(*DX, h), "z", 5, 8, 4), STAHL)
dazu("Buchse_0810_J4", ring(u(*DX, 149.7), "z", 10, 5, 4), STAHL)
dazu("Riemen_GT2_J4", riemen(D4, 22.92, D4 + 51.3 * uw4, 6.4, 130.7, 140.7, 1.1, u), RIEMEN)
dazu("Riemen_3M_J4", riemen(DX, 7.64, (0, 0), 30.56, 144.7, 159.7, 1.8, u), RIEMEN)
for n in ("Endschalter_KW11", "Rolle_KW11", "Schalter_KW11_J5", "Rolle_J5", "Anschlagstift"):
    dazu(n, grob[n], MOTOR if "alter" in n else STAHL)
ZW5, M5 = np.array([27.99, 225.06]), np.array([0.0, 202.3])
dazu("Motor_J5", motor(q(*M5, 25), "y", 34, 2, 24), MOTOR)
dazu("Ritzel_J5", np.concatenate([ring(q(*M5, 37.5), "y", 11, 4.9, 2.5), ring(q(*M5, 31.5), "y", 6, 6.5, 2.5), ring(q(*M5, 48.5), "y", 1, 6.5, 2.5)]), STAHL)
dazu("Lager_6804_R", lager(q(0, U5, 24.4), "y", 7, 16, 10), STAHL)
dazu("Lager_6804_Lasche", lager(q(0, U5, 65.5), "y", 7, 16, 10), STAHL)
dazu("Lager_6806_L", lager(q(0, U5, -31.4), "y", 7, 21, 15), STAHL)
dazu("Welle_J5", grob["Stange_J5"], STAHL)
dazu("Anlaufscheibe_J5", ring(q(*ZW5, 65.6), "y", 0.5, 7, 4), STAHL)
for i, y in enumerate((36.3, 41.3)):
    dazu("Lager_688_J5_%d" % i, lager(q(*ZW5, y), "y", 5, 8, 4), STAHL)
dazu("Buchse_0810_J5", ring(q(*ZW5, 55.5), "y", 10, 5, 4), STAHL)
dazu("Riemen_GT2_J5", riemen(M5, 4.84, ZW5, 25.21, 38, 48, 1.4, q), RIEMEN)
dazu("Riemen_3M_J5", riemen(ZW5, 7.26, (0, U5), 28.27, 50.5, 65.5, 2.2, q), RIEMEN)
dazu("Riemen_5M_J3", insel([-60.8, -12.5, 302.3], [60.8, 12.5, 460.8]), RIEMEN)
for n in ("Handzapfen_R", "Handzapfen_L"):
    dazu(n, grob[n], SCHWARZ)
dazu("Hand", np.concatenate([insel([-57.3, -23.4, 638.0], [18.5, 45.0, 708.0]), insel([-57.3, -23.4, 682.0], [-17.9, 23.4, 702.9])] + [grob[n] for n in ("Motor_J6", "Riemenschutz_J6", "Handzapfen_R", "Handzapfen_L")]), WEISS)

# ---------------------------------------------------------------- Einsaetze, Schrauben, Magnete (Plaetze aus den Skripten)
arm = lambda r, g: (r * math.cos(math.radians(g)), Z0 + r * math.sin(math.radians(g)))
W_UA, R_UA = (66.6, 77.3, 102.7, 113.4), 53.5
OBEN = [(19, 126), (30, 126), (19, 136.5), (30, 136.5)]
PFOSTEN = [(41.0, 12.0), (41.0, -12.0), (-48.0, 53.0), (-60.0, -30.0)]
EX_P = [D4 + 13.5 * np.array([math.cos(w), math.sin(w)]) for w in (math.atan2(ud4[1], ud4[0]) + math.radians(g) for g in (0, 60, -60))]
lok = lambda r, t: pol(r, PH) + t * pol(1, PH + 90)
BOCK_S = [lok(50.0, 0.0), lok(37.0, 11.5), lok(37.0, -11.5)]
T_KANTE = -(3.2 + 0.4 + 2.35) + 2.35 - 10.0
SW4 = [lok(64.6 - x, T_KANTE - 3.1) for x in (5.1, 14.6)]
RAD_S = [pol(13.9, 60 * i + 10) for i in range(6)]
FL_S = [RAD_S[i] for i in (0, 1, 2, 3, 5)]
SL5 = [(28.4, 182.5), (28.4, 191.0), (-28.4, 182.5), (-28.4, 191.0)]
LF5 = [(28.4, 183.4), (28.4, 191.4)]
MS5 = [p for p in (M5 + [a * 15.5, b * 15.5] for a in (-1, 1) for b in (-1, 1)) if np.linalg.norm(p - ZW5) > 30]
e53 = (ZW5 - [0, U5]) / np.linalg.norm(ZW5 - [0, U5])
BU5 = ZW5 - 0.6 * np.array([-e53[1], e53[0]])
DM = pol(1, -20)
_x = 29.0 * math.sin(math.radians(111.5))
SW5 = [(_x + 0.6 - d, U5 + 29.0 * math.cos(math.radians(111.5)) - 2.5 - 6.8 - 3.1) for d in (5.1, 14.6)]
G = {}                                                       # Gruppen: Name -> Koerper


def gruppe(name, liste, farbe=STAHL):
    G[name] = []
    for i, T in enumerate(liste):
        dazu("%s#%d" % (name, i), T, farbe)
        G[name].append("%s#%d" % (name, i))


yv = {1: (0, -1, 0), -1: (0, 1, 0)}                          # nach innen, von rechts (1) bzw. links (-1)
xz = lambda p, y: (p[0], y, p[1])
gruppe("E_Z72_innen", [einsatz(xz(arm(25, 30 + 60 * i), 14), yv[1]) for i in range(6)])
gruppe("E_Z72_platte", [einsatz(xz(arm(R_UA, w), -25), yv[-1]) for w in W_UA])
gruppe("E_Gelenk", [einsatz(xz(arm(R_UA, w), 25), yv[1]) for w in W_UA])
gruppe("E_Geh_R", [einsatz(q(x, h, 24.8), yv[1]) for x, h in OBEN])
gruppe("E_Geh_L", [einsatz(q(x, h, -24.8), yv[-1]) for x, h in OBEN])
gruppe("E_Ex_unten", [einsatz(u(*p, 120), (0, 0, 1)) for p in EX_P])
gruppe("E_Ex_oben", [einsatz(u(*p, 169), (0, 0, -1)) for p in EX_P])
gruppe("E_Pfosten", [einsatz(u(*p, 142.5 - (1.8 if i > 1 else 0)), (0, 0, 1)) for i, p in enumerate(PFOSTEN)])
gruppe("E_Bock", [einsatz(u(*p, 169), (0, 0, -1)) for p in BOCK_S])
gruppe("E_Rad", [einsatz(u(*p, 174), (0, 0, -1)) for p in FL_S])
gruppe("E_Gabel_L", [einsatz(q(x, h, -25), (0, 1, 0)) for x, h in SL5])
gruppe("E_Gabel_Lasche", [einsatz(q(x, h, 33), (0, -1, 0)) for x, h in LF5])
_md = (DM[0], 0, DM[1])
gruppe("E_Lasche", [einsatz((BU5[0] + 12.6 * DM[0], 72.2, Z0 + BU5[1] + 12.6 * DM[1]), (-_md[0], 0, -_md[2]))])
gruppe("S_Fuss", [schraube(xz(arm(25, 30 + 60 * i), 29.5), yv[1], 20) for i in range(6)])
gruppe("S_Motor4", [schraube(u(M4[0] + a * 15.5, M4[1] - 15.5, 124), (0, 0, -1), 8) for a in (-1, 1)])
gruppe("S_Ex_unten", [schraube(u(*EX_P[0], 117), (0, 0, 1), 8)])
gruppe("S_Ex_oben", [schraube(u(*EX_P[0], 172), (0, 0, -1), 8)])
gruppe("S_Gehaeuse", [schraube(u(*p, 128.5), (0, 0, 1), 20) for p in PFOSTEN])
gruppe("S_Bock", [senk(u(*p, 175.2), (0, 0, -1), 12) for p in BOCK_S])
gruppe("S_KW11_4", [schraube(u(*p, 175.4), (0, 0, -1), 12, 2) for p in SW4])
gruppe("S_Platte_R", [schraube(xz(arm(R_UA, w), 29.5), yv[1], 10) for w in W_UA] + [schraube(q(x, h, 29.5), yv[1], 10) for x, h in OBEN])
gruppe("S_Platte_L", [schraube(xz(arm(R_UA, w), -29.5), yv[-1], 10) for w in W_UA] + [schraube(q(x, h, -29.5), yv[-1], 10) for x, h in OBEN])
gruppe("S_Flansch", [senk(u(*p, 180), (0, 0, -1), 10) for p in FL_S])
gruppe("S_Nase", [senk(u(*pol(21.0, PH + 180), 180), (0, 0, -1), 6)])
gruppe("S_Motor5", [schraube(q(*p, 29.5), yv[1], 8) for p in MS5])
gruppe("S_Gabel_L", [schraube(q(x, h, -29.5), yv[-1], 10) for x, h in SL5])
gruppe("S_Lasche", [senk(q(x, h, 38.0), yv[1], 10) for x, h in LF5])
gruppe("S_M5", [schraube(q(0, U5, 72.0), yv[1], 40, 5)])
gruppe("S_Made", [dreh((BU5[0] + 13.0 * DM[0], 72.2, Z0 + BU5[1] + 13.0 * DM[1]), (-_md[0], 0, -_md[2]), [(1.5, 0), (6, 0), (6, 1.5), (0, 1.5), (0, 0.8), (1.5, 0.8)], 32)])
gruppe("S_KW11_5", [schraube(q(*p, -39.4), yv[-1], 12, 2) for p in SW5])
MAG = {"Seitenplatte_R": (1, 33.0, [(-5.0, 494.0), (-5.0, 530.0), (21.0, 516.0)]), "Seitenplatte_L": (-1, 33.0, [(5.0, 496.0), (5.0, 522.0), (25.0, 506.0)]),
       "Gabel_R": (1, 33.0, [(-21.4, 625.6), (-24.4, 592.6)]), "Lasche_J5": (1, 76.5, [(30.0, 604.0)]),
       "Gabel_L": (-1, 33.0, [(25.0, 613.0), (-24.4, 640.6), (-21.4, 598.6)])}
for n, (s, y, pk) in MAG.items():
    gruppe("Mag_" + n, [magnet((x, s * (y - 1), z), yv[s]) for x, z in pk])

# ---------------------------------------------------------------- Bilder
FUSS = ["Z72_J3", "Gelenkscheibe_J3_R", "Lager_608_L", "Lager_608_R", "Innenrohr_J3", "Distanzring_J3", "S_Fuss"]
J4A = ["Gehaeuse_unten", "Lager_6806_A", "Motor_J4", "Ritzel_J4", "S_Motor4"]
J4B = J4A + ["Exzenter_unten", "S_Ex_unten", "Stange_J4", "Doppelrad_J4", "Lager_688_J4_0", "Lager_688_J4_1", "Buchse_0810_J4", "Anlaufscheibe_J4", "Riemen_GT2_J4"]
J4C = J4B + ["Zapfen_J4", "Rad_J4", "Lager_6808_B", "Riemen_3M_J4"]
J4D = J4C + ["Gehaeuse_oben", "S_Gehaeuse"]
J4E = J4D + ["Exzenter_oben", "S_Ex_oben"]
J4F = J4E + ["Bock_J4", "Pendel_J4", "S_Bock", "Endschalter_KW11", "Rolle_KW11", "S_KW11_4"]
PL = ["Seitenplatte_R", "Seitenplatte_L", "S_Platte_R", "S_Platte_L"]
V1 = ["Gabel_R", "Nase_J4", "S_Nase", "S_Flansch", "Lager_6804_R"]
V2 = V1 + ["Motor_J5", "Ritzel_J5", "S_Motor5"]
V3 = V2 + ["Hand", "Gabel_L", "Lager_6806_L", "S_Gabel_L"]
V4 = V3 + ["Buchse_innen", "Welle_J5", "Doppelrad_J5", "Lager_688_J5_0", "Lager_688_J5_1", "Buchse_0810_J5", "Riemen_GT2_J5", "Rad_J5", "Riemen_3M_J5"]
V5 = V4 + ["Anlaufscheibe_J5", "Buchse_aussen", "Lager_6804_Lasche", "Lasche_J5", "Zapfen_J5", "S_Lasche", "S_M5"]
V6 = V5 + ["S_Made", "Schalter_KW11_J5", "Rolle_J5", "S_KW11_5", "Anschlagstift"]
OA_R = ["Platte_R", "OA_Rest"]
dazu("Ritzel_5M_J3", insel([-30.4, -22.0, 303.9], [2.0, 14.0, 336.4]), STAHL)
dazu("Huelse_WZ3_links", insel([-20.0, -34.9, 314.1], [-8.2, -22.1, 325.8]), WEISS)
dazu("OA_Rest", np.concatenate([grob["Motor_J3_17CS04A"]] + [insel(*b) for b in (
    ([-25.0, -35.0, 278.0], [35.0, 35.0, 298.0]),
    ([-67.5, 45.5, 292.9], [24.4, 55.5, 424.4]),
    ([-54.7, 59.5, 279.5], [26.5, 74.5, 410.0]),
    ([-4.0, -55.0, 396.0], [4.0, 78.0, 404.0]),
    ([-67.7, 37.0, 292.4], [-51.3, 59.0, 309.0]),
    ([-31.8, 35.0, 298.0], [6.2, 54.2, 337.0]),
    ([-53.0, 58.0, 280.9], [24.9, 74.5, 359.3]),
    ([-53.3, 74.5, 280.9], [25.0, 76.3, 359.1]),
    ([-18.0, -46.2, 316.2], [-10.1, 77.4, 324.1]),
    ([-20.0, 14.1, 314.1], [-8.2, 34.9, 325.8]),
    ([-24.2, 43.8, 376.2], [24.2, 74.5, 423.8]),
    ([-8.0, 74.6, 392.4], [8.0, 76.1, 407.6]))]), WEISS)

# Bild: alt = schon verbaut, neu = {Koerper oder Gruppe: Verschiebung}, blick, kugel = {Nr: Koerper}, glas = halb durchsichtig,
# lage = {Koerper: (Achse, Grad)} vor dem Verschieben um die Mitte drehen
BILDER = {}


def bild(name, alt=(), neu=None, blick=(1, -0.8, 0.5), kugel=None, glas=(), echt=False, kopien=(), linien=True, oben=(0, 0, 1)):
    BILDER[name] = dict(alt=list(alt), neu=neu or {}, blick=blick, kugel=kugel or {}, glas=list(glas), echt=echt, kopien=list(kopien), linien=linien, oben=oben)


exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "bildliste.py"), encoding="utf-8").read())

# ---------------------------------------------------------------- Ausgabe
ziel = sys.argv[1]
os.makedirs(ziel, exist_ok=True)
daten, koerper = bytearray(), {}
for n, T in K.items():
    P = T.astype("<f4")
    koerper[n] = dict(ab=len(daten), n=int(P.size), farbe=FARBE[n])
    daten += P.tobytes()
auf = lambda n: G.get(n, [n])
for nm, b in BILDER.items():
    b["alt"] = [k for n in b["alt"] if n not in b["neu"] for k in auf(n)]
    b["neu"] = [[k, list(v)] for n, v in b["neu"].items() for k in auf(n)]
    b["glas"] = [k for n in b["glas"] for k in auf(n)]
    b["kopien"] = [[k, r, list(v), f, m] for n, r, v, f, m in b["kopien"] for k in auf(n)]
    b["kugel"] = {str(i): auf(n) for i, n in b["kugel"].items()}
    for k in b["alt"] + [x[0] for x in b["neu"]] + [x for l in b["kugel"].values() for x in l]:
        assert k in koerper, (nm, k)
open(os.path.join(ziel, "szenen.bin"), "wb").write(daten)
json.dump(dict(koerper=koerper, bilder=BILDER), open(os.path.join(ziel, "szenen.json"), "w"))
print(len(koerper), "Koerper,", len(BILDER), "Bilder,", len(daten) // 1024, "KB")
