# Bilder der Bauanleitung Unterarm. Wird von szenen.py ausgefuehrt (Namen dort).
def rot(r, p):
    a = np.array(r[:3], float) / np.linalg.norm(r[:3]); w = math.radians(r[3]); p = np.asarray(p, float)
    return p * math.cos(w) + np.cross(a, p) * math.sin(w) + a * a.dot(p) * (1 - math.cos(w))


def kop(alt, neu, r, m, v):
    """Kopie einer Gruppe: um r = (x, y, z, Grad) durch m drehen, dann um v schieben; neu = {Name: Verschiebung vor dem Drehen}."""
    return [(n, r, tuple(v), "alt", m) for n in alt] + [(n, r, tuple(rot(r, s) + np.array(v, float)), "neu", m) for n, s in neu.items()]


OHNE = lambda l, *weg: [n for n in l if n not in weg]
BLOCK4 = J4F                                                  # Getriebe J4 komplett
UNTEN = FUSS + J4F + PL

# --- Uebersicht
bild("00_fertig", UNTEN + V6, blick=(1, 0.9, 0.35), echt=True,
     kopien=kop(UNTEN + V6, {}, (0, 0, 1, 150), (0, 0, 560), (-150, 190, 0)))

# --- Vorarbeiten
bild("01_einsaetze_fuss", ["Z72_J3"], {"E_Z72_innen": (0, 14, 0)}, blick=(0.75, 1, 0.45),
     kopien=kop(["Z72_J3"], {"E_Z72_platte": (0, -14, 0)}, (0, 0, 1, 180), (0, 0, 400), (-150, 0, 0))
     + kop(["Gelenkscheibe_J3_R"], {"E_Gelenk": (0, 14, 0)}, (0, 0, 1, 0), (0, 0, 400), (150, 0, 0)))
bild("02_einsaetze_j4", ["Gehaeuse_unten"], {"E_Geh_R": (0, 12, 0)}, blick=(0.5, 1, 0.8),
     kopien=kop(["Gehaeuse_unten"], {"E_Ex_unten": (0, 0, -12), "E_Geh_L": (0, -12, 0)}, (1, 0, 0, 180), (0, 0, 530), (0, 0, -120))
     + kop(["Gehaeuse_oben"], {"E_Ex_oben": (0, 0, 12), "E_Bock": (0, 0, 12)}, (0, 0, 1, 0), (0, 0, 550), (-155, 0, 0))
     + kop(["Gehaeuse_oben"], {"E_Pfosten": (0, 0, -14)}, (1, 0, 0, 180), (0, 0, 550), (-155, 0, -120))
     + kop(["Rad_J4"], {"E_Rad": (0, 0, 12)}, (0, 0, 1, 0), (0, 0, 550), (-270, 0, -50)))
# --- Fuss J3
bild("03_lager_fuss", ["Z72_J3", "Gelenkscheibe_J3_R"], {"Lager_608_R": (0, 45, 0)}, blick=(0.8, 1, 0.4), kugel={},
     kopien=kop(["Z72_J3"], {"Lager_608_L": (0, -50, 0)}, (0, 0, 1, 180), (0, 0, 400), (-160, 0, 0)))
bild("04_fuss", ["Z72_J3", "Lager_608_L"], {"Innenrohr_J3": (0, 45, 0), "Gelenkscheibe_J3_R": (0, 85, 0), "Lager_608_R": (0, 85, 0), "S_Fuss": (0, 130, 0), "Riemen_5M_J3": (0, 0, 0)},
     blick=(1, 0.75, 0.4), kugel={"1": "Z72_J3", "2": "Riemen_5M_J3", "3": "Innenrohr_J3", "4": "Gelenkscheibe_J3_R", "5": "S_Fuss"})
# --- Getriebe J4
bild("05_motor_j4", ["Gehaeuse_unten"], {"Lager_6806_A": (0, 0, 45), "Motor_J4": (0, 0, -50), "Ritzel_J4": (0, 0, -50), "S_Motor4": (0, 0, 60)},
     blick=(-1, -0.9, 0.75), kugel={"1": "Lager_6806_A", "2": "Ritzel_J4", "3": "Motor_J4", "4": "S_Motor4"})
bild("06_exzenter_unten", J4A, {"Exzenter_unten": (0, 0, -45), "S_Ex_unten": (0, 0, -75)}, blick=(-1, 0.75, -0.7),
     kugel={"1": "Exzenter_unten", "2": "S_Ex_unten"})
bild("07_doppelrad", J4A + ["Exzenter_unten", "S_Ex_unten"],
     {"Stange_J4": (0, 0, 45), "Doppelrad_J4": (0, 0, 75), "Lager_688_J4_0": (0, 0, 50), "Lager_688_J4_1": (0, 0, 62), "Buchse_0810_J4": (0, 0, 95), "Anlaufscheibe_J4": (0, 0, 118), "Riemen_GT2_J4": (0, 0, 0)},
     blick=(-0.9, 1, 0.55), kugel={"1": "Stange_J4", "2": "Doppelrad_J4", "3": "Buchse_0810_J4", "4": "Anlaufscheibe_J4", "5": "Riemen_GT2_J4"})
bild("08_rad_j4", J4B, {"Zapfen_J4": (0, 0, 40), "Riemen_3M_J4": (0, 0, 0), "Rad_J4": (0, 0, 85), "Lager_6808_B": (0, 0, 125)},
     blick=(0.9, 1, 0.6), kugel={"1": "Zapfen_J4", "2": "Rad_J4", "3": "Lager_6808_B", "4": "Riemen_3M_J4"})
bild("09_gehaeuse_oben", J4C, {"Gehaeuse_oben": (0, 0, 55), "S_Gehaeuse": (0, 0, -45)}, blick=(1, 1, -0.45),
     kugel={"1": "Gehaeuse_oben", "2": "S_Gehaeuse"})
bild("10_spannen_j4", J4D, {"Exzenter_oben": (0, 0, 40), "S_Ex_oben": (0, 0, 65)}, blick=(-1, 0.35, 0.8), glas=["Gehaeuse_oben", "Gehaeuse_unten"],
     kugel={"1": "Exzenter_oben", "2": "S_Ex_oben", "3": "Riemen_3M_J4", "4": "Exzenter_unten", "5": "Riemen_GT2_J4", "6": "S_Motor4"})
bild("11_anschlag_j4", J4E, {"Pendel_J4": (0, 0, 14), "Bock_J4": (0, 0, 34), "S_Bock": (0, 0, 55)}, blick=(-1, -0.9, 0.7),
     kugel={"1": "Pendel_J4", "2": "Bock_J4", "3": "S_Bock"})
bild("12_schalter_j4", J4E + ["Pendel_J4", "Bock_J4", "S_Bock"], {"Endschalter_KW11": (0, 0, 14), "Rolle_KW11": (0, 0, 14), "S_KW11_4": (0, 0, 34)}, blick=(-1, -0.7, 0.8),
     kugel={"1": "Endschalter_KW11", "2": "S_KW11_4"})
bild("13_kleben", ["Lager_6808_B"], {"Zapfen_J4": (0, 0, -34), "Rad_J4": (0, 0, 0)}, blick=(1, 0.6, -0.35), kugel={"1": "Zapfen_J4", "2": "Rad_J4", "3": "Lager_6808_B"})
# --- Ellbogen
bild("14_platte_r", FUSS + J4F, {"Seitenplatte_R": (0, 40, 0), "S_Platte_R": (0, 70, 0)}, blick=(1, 1, 0.25), kugel={"1": "Seitenplatte_R", "2": "S_Platte_R"})
bild("15_platte_l", FUSS + J4F + ["Seitenplatte_R", "S_Platte_R"], {"Seitenplatte_L": (0, -40, 0), "S_Platte_L": (0, -70, 0)}, blick=(-0.7, -1, 0.25), kugel={"1": "Seitenplatte_L", "2": "S_Platte_L"})
bild("16_auf_achse", OA_R, {n: (0, -115, 0) for n in UNTEN if n not in ("Distanzring_J3",)} | {"Distanzring_J3": (0, -20, 0), "Riemen_5M_J3": (0, -115, 0), "Ritzel_5M_J3": (0, -115, 0), "Huelse_WZ3_links": (0, -150, 0)}, blick=(1, -0.75, 0.35),
     kugel={"1": "Z72_J3", "2": "Distanzring_J3", "3": "Riemen_5M_J3", "4": "Ritzel_5M_J3", "5": "Huelse_WZ3_links"}, linien=False)
# --- Vorderer Unterarm J5
bild("17_einsaetze_j5", ["Gabel_R"], {"E_Gabel_L": (0, -14, 0), "Lager_6804_R": (0, -45, 0)}, blick=(-0.7, -1, 0.35),
     kopien=kop(["Gabel_R"], {"E_Gabel_Lasche": (0, 14, 0)}, (0, 0, 1, 180), (0, 0, 620), (-105, 60, 0))
     + kop(["Lasche_J5"], {"E_Lasche": tuple(-14 * np.array([-DM[0], 0, -DM[1]])), "Lager_6804_Lasche": (0, -45, 0)}, (0, 0, 1, 0), (0, 0, 620), (100, -30, 0)))
OBEN4 = ["Gehaeuse_oben", "Exzenter_oben", "S_Ex_oben", "Rad_J4", "Lager_6808_B", "Bock_J4", "Pendel_J4", "S_Bock", "Endschalter_KW11", "Rolle_KW11", "S_KW11_4"]
bild("18_gabel_r", OBEN4, {"Gabel_R": (0, 0, 45), "Lager_6804_R": (0, 0, 45), "Nase_J4": (0, 0, 20), "S_Nase": (0, 0, 100), "S_Flansch": (0, 0, 100)}, blick=(0.75, -1, 0.75),
     kugel={"1": "Nase_J4", "2": "Gabel_R", "3": "S_Nase", "4": "S_Flansch"})
bild("19_motor_j5", OBEN4 + V1, {"Motor_J5": (0, -70, 0), "Ritzel_J5": (0, -70, 0), "S_Motor5": (0, 45, 0)}, blick=(-0.8, -1, 0.4), kugel={"1": "Motor_J5", "2": "Ritzel_J5", "3": "S_Motor5"},
     kopien=kop(OBEN4 + V1, {"S_Motor5": (0, 40, 0), "Motor_J5": (0, 0, 0), "Ritzel_J5": (0, 0, 0)}, (0, 0, 1, 180), (0, 0, 620), (-135, 170, 0)))
bild("20_hand", OBEN4 + V2, {"Hand": (0, -65, 0), "Lager_6806_L": (0, -120, 0), "Gabel_L": (0, -140, 0), "S_Gabel_L": (0, -165, 0)}, blick=(-0.8, -1, 0.4),
     kugel={"1": "Hand", "2": "Lager_6806_L", "3": "Gabel_L", "4": "S_Gabel_L"})
bild("21_zwischenwelle", OBEN4 + V3, {"Buchse_innen": (0, 35, 0), "Welle_J5": (0, 35, 0), "Doppelrad_J5": (0, 95, 0), "Lager_688_J5_0": (0, 78, 0), "Lager_688_J5_1": (0, 86, 0), "Buchse_0810_J5": (0, 118, 0), "Riemen_GT2_J5": (0, 0, 0)},
     blick=(1, 0.75, 0.35), kugel={"1": "Buchse_innen", "2": "Welle_J5", "3": "Doppelrad_J5", "4": "Riemen_GT2_J5"})
V4A = V3 + ["Buchse_innen", "Welle_J5", "Doppelrad_J5", "Lager_688_J5_0", "Lager_688_J5_1", "Buchse_0810_J5", "Riemen_GT2_J5"]
bild("22_rad_j5", OBEN4 + V4A, {"Rad_J5": (0, 60, 0), "Riemen_3M_J5": (0, 60, 0)}, blick=(1, 0.75, 0.35), kugel={"1": "Rad_J5", "2": "Riemen_3M_J5"})
bild("23_lasche", OBEN4 + V4, {"Anlaufscheibe_J5": (0, 25, 0), "Buchse_aussen": (0, 45, 0), "Lasche_J5": (0, 65, 0), "Lager_6804_Lasche": (0, 40, 0), "Zapfen_J5": (0, 95, 0), "S_M5": (0, 135, 0), "S_Lasche": (0, 125, 0)}, blick=(1, 0.75, 0.35),
     kugel={"1": "Anlaufscheibe_J5", "2": "Buchse_aussen", "3": "Lasche_J5", "4": "S_Lasche", "5": "Zapfen_J5", "6": "S_M5"})
bild("24_spannen_j5", OBEN4 + V5, {"Schluessel_J5": (0, 22, 0), "S_Made": tuple(18 * np.array([DM[0], 0, DM[1]]))}, blick=(1, 0.65, 0.2),
     kugel={"1": "Schluessel_J5", "2": "Riemen_3M_J5", "3": "S_Made", "4": "Riemen_GT2_J5"})
bild("25_schalter_j5", OBEN4 + V5 + ["S_Made", "Anschlagstift"], {"Schalter_KW11_J5": (0, -20, 0), "Rolle_J5": (0, -20, 0), "S_KW11_5": (0, -45, 0)}, blick=(-0.8, -1, 0.35), kugel={"1": "Schalter_KW11_J5", "2": "S_KW11_5"})
_u, _v = J4F + PL + V6, {"Mag_" + n: (0, s * 14, 0) for n, (s, y, p) in MAG.items()}
bild("26_magnete", _u, {n: v for n, v in _v.items() if v[1] > 0}, blick=(0.35, 1, 0.2),
     kopien=kop(_u, {n: v for n, v in _v.items() if v[1] < 0}, (0, 0, 1, 180), (0, 0, 560), (-150, 30, 0)))
