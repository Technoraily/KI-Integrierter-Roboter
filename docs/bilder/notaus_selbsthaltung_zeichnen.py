"""Zeichnet den Schaltplan Not-Aus mit Selbsthaltung (Master-Pult, Entwurf Stand Gutachten R1, 12.12.2026).

Aufruf:  python docs/bilder/notaus_selbsthaltung_zeichnen.py
Ergebnis: docs/schema/notaus-selbsthaltung.png
Beschreibung: docs/schema/notaus-selbsthaltung.md
"""

from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

B, H = 2000, 1900
WEISS, TEXT, HELL = (255, 255, 255), (30, 30, 30), (110, 116, 126)
ROT, SCHW, BLAU, GRUEN, ORANGE = (200, 40, 40), (30, 30, 30), (30, 90, 200), (30, 140, 70), (230, 130, 20)
KASTEN_G, KASTEN_P = (244, 247, 251), (255, 250, 238)

bild = Image.new("RGB", (B, H), WEISS)
z = ImageDraw.Draw(bild)


def font(g, fett=False):
    return ImageFont.truetype("C:/Windows/Fonts/arialbd.ttf" if fett else "C:/Windows/Fonts/arial.ttf", g)


F, FK, FG, FT = font(24), font(20), font(30, True), font(40, True)


def t(x, y, s, f=F, c=TEXT, anker="la"):
    z.text((x, y), s, font=f, fill=c, anchor=anker)


def linie(punkte, farbe=SCHW, d=5):
    z.line(punkte, fill=farbe, width=d, joint="curve")


def punkt(x, y, farbe=SCHW):
    z.ellipse((x - 9, y - 9, x + 9, y + 9), fill=farbe)


def klemme(x, y, s, seite="r"):
    z.ellipse((x - 7, y - 7, x + 7, y + 7), outline=TEXT, width=3, fill=WEISS)
    if seite == "r":
        t(x + 14, y, s, FK, anker="lm")
    elif seite == "l":
        t(x - 14, y, s, FK, anker="rm")
    elif seite == "o":
        t(x, y - 14, s, FK, anker="mb")
    else:
        t(x, y + 14, s, FK, anker="mt")


def umbruch(text, breite=1900):
    woerter, zeilen, akt = text.split(" "), [], ""
    for w in woerter:
        probe = (akt + " " + w).strip()
        if z.textlength(probe, font=F) > breite and akt:
            zeilen.append(akt)
            akt = "   " + w
        else:
            akt = probe
    zeilen.append(akt)
    return zeilen


def kasten(x0, y0, x1, y1, farbe, titel):
    z.rounded_rectangle((x0, y0, x1, y1), radius=18, fill=farbe, outline=HELL, width=3)
    t(x0 + 20, y0 + 14, titel, FG)


def oeffner(x, y0, y1, farbe=SCHW):
    """Öffner senkrecht: Kontakt geschlossen gezeichnet (Ruhezustand), mit Querstrich."""
    m = (y0 + y1) // 2
    linie([(x, y0), (x, m - 35)], farbe)
    linie([(x, m + 35), (x, y1)], farbe)
    linie([(x - 28, m + 35), (x + 4, m - 35)], farbe)  # Schaltmesser
    linie([(x - 18, m - 35), (x + 18, m - 35)], farbe, 4)  # Anschlagbalken (Öffner)


def schliesser(x, y0, y1, farbe=SCHW):
    """Schliesser senkrecht: Kontakt offen gezeichnet (Ruhezustand)."""
    m = (y0 + y1) // 2
    linie([(x, y0), (x, m - 35)], farbe)
    linie([(x, m + 35), (x, y1)], farbe)
    linie([(x - 6, m + 35), (x + 34, m - 25)], farbe)


# ---- Rahmen -------------------------------------------------------------------------
t(40, 24, "Not-Aus mit Selbsthaltung (Entwurf, Gutachten Runde 3: 8/10 mit Bedingungen, 12.12.2026)", FT)
t(40, 76, "Ruhezustand gezeichnet: Not-Aus nicht gedrückt (Öffner geschlossen), Relais abgefallen, blauer Taster nicht gedrückt.", F, HELL)
kasten(40, 130, 1130, 1240, KASTEN_G, "Elektronikgehäuse")
kasten(1380, 130, 1960, 1240, KASTEN_P, "Master-Pult (frei auf dem Tisch)")

# ---- Schienen -----------------------------------------------------------------------
Y24, YC, YA, YB, Y0 = 220, 470, 640, 760, 1150
linie([(80, Y24), (940, Y24)], ROT)
t(80, Y24 - 34, "+24 V vom Netzteil (hinter F2; F2 für den ganzen Arm neu bemessen)", F, ROT)
linie([(80, Y0), (1850, Y0)], SCHW)
t(80, Y0 + 14, "0 V (Netzteil −V, Octopus-GND). Gemeinsamer Rückleiter, in Pin 3 des GX16", F)

# F3 Sicherung 1 A in der Taster-Zuleitung
z.rectangle((940, Y24 - 18, 1020, Y24 + 18), outline=ROT, width=4, fill=WEISS)
linie([(950, Y24), (1010, Y24)], ROT, 3)
t(980, Y24 - 30, "F3  0,5 A", FK, ROT, "mb")
linie([(1020, Y24), (1250, Y24)], ROT)

# ---- Relais K1: Kontakt 30/87 --------------------------------------------------------
KX = 250
linie([(KX, Y24), (KX, 290)], ROT)
punkt(KX, Y24, ROT)
schliesser(KX, 290, 440, SCHW)
t(KX + 52, 345, "K1 Arbeitskontakt (Schliesser)", FK)
t(KX + 52, 372, "Kfz-Relais JD2912, 24 V (Kontaktwert bei 24 V DC prüfen)", FK, HELL)
klemme(KX, 275, "30", "l")
klemme(KX, 455, "87", "l")
linie([(KX, 455), (KX, YC)], SCHW)
# C-Schiene = geschaltete 24 V (nur Motorspannung)
linie([(100, YC), (450, YC)], ROT)
punkt(KX, YC, ROT)
t(KX + 14, YC - 36, "C = Motor-24 V", F, ROT)

# ---- D3 trennt C und H -----------------------------------------------------------------
z.polygon([(455, YC - 22), (455, YC + 22), (498, YC)], fill=TEXT)
linie([(502, YC - 24), (502, YC + 24)], SCHW, 5)
t(400, YC + 34, "D3 1N4007", FK, anker="la")
linie([(450, YC), (456, YC)], ROT)
linie([(502, YC), (1010, YC)], ROT)
punkt(OXH := 330, YC, ROT)
t(620, YC - 36, "H = Spulenplus, Taster (Pin 5)", F, ROT)

# PTC in Pin 5
z.rectangle((1010, YC - 18, 1100, YC + 18), outline=ROT, width=4, fill=WEISS)
t(1055, YC - 30, "PTC 0,5 A", FK, ROT, "mb")
linie([(1100, YC), (1250, YC)], ROT)

# ---- Spule K1 und Freilaufdiode ------------------------------------------------------
SX = 600
linie([(SX, YC), (SX, 520)], ROT)
punkt(SX, YC, ROT)
klemme(SX, 525, "85", "l")
z.rectangle((SX - 30, 545, SX + 30, 615), outline=TEXT, width=4, fill=WEISS)
t(SX - 46, 580, "K1 Spule 24 V", FK, anker="rm")
klemme(SX, 635, "86", "l")
linie([(SX, 525), (SX, 545)], SCHW)
linie([(SX, 615), (SX, YA)], SCHW)
linie([(SX, YA), (1250, YA)], SCHW)
DX = 760
linie([(DX, YC), (DX, 500)], ROT)
punkt(DX, YC, ROT)
z.polygon([(DX - 20, 575), (DX + 20, 575), (DX, 540)], fill=TEXT)  # Spitze nach oben: Kathode oben
linie([(DX - 22, 540), (DX + 22, 540)], SCHW, 5)
linie([(DX, 500), (DX, 540)], SCHW)
linie([(DX, 575), (DX, YA)], SCHW)
punkt(DX, YA)
punkt(SX, YA)
t(DX + 34, 540, "D1 1N4007 direkt an 85/86", FK, anker="lm")
t(DX + 34, 566, "(Kathode an H)", FK, HELL, "lm")

# ---- Octopus -------------------------------------------------------------------------
kasten(150, 700, 700, 1010, (232, 238, 247), "")
t(350, 880, "BTT Octopus Pro", FG)
t(350, 920, "F446, grblHAL", FK, HELL)
OX = 330
linie([(OX, YC), (OX, 800)], ROT)
punkt(OX, YC, ROT)
klemme(OX, 805, "Motor-Power +24 V", "r")
klemme(700, YB, "PF3 (E-Stop)", "l")
klemme(OX, 975, "GND", "r")
linie([(OX, 975), (OX, Y0)], SCHW)
punkt(OX, Y0)
t(350, 1030, "Board-Versorgung getrennt hinter F2,", FK, HELL)
t(350, 1056, "nur Motor-Power an C (am Board prüfen)", FK, HELL)

# TVS an Motor-Power (nach Messung)
linie([(100, YC), (100, 1040)], ROT)
punkt(100, YC, ROT)
z.polygon([(82, 1040), (118, 1040), (100, 1068)], fill=TEXT)
z.polygon([(82, 1096), (118, 1096), (100, 1068)], fill=TEXT)
linie([(100, 1096), (100, Y0)], SCHW)
punkt(100, Y0)
t(146, 1050, "TVS an C", FK)
t(146, 1076, "(nach Messung)", FK, HELL)

# Entladewiderstand R3 an C (gegen Wiederanlauf über D3 aus geladenen Kondensatoren)
linie([(130, YC), (130, 560)], ROT)
punkt(130, YC, ROT)
z.rectangle((112, 560, 148, 640), outline=ROT, width=4, fill=WEISS)
linie([(130, 640), (130, Y0)], SCHW)
punkt(130, Y0)
t(156, 585, "R3 2,2 kΩ 1 W", FK, ROT, "lm")
t(156, 611, "entlädt C", FK, HELL, "lm")

# PF3-Schutz: Z-Diode 3,3 V und 10 nF am Octopus, 2,2 kΩ in der Ader
linie([(700, YB), (1250, YB)], BLAU)
punkt(760, YB, BLAU)
punkt(880, YB, BLAU)
z.polygon([(742, 960), (778, 960), (760, 925)], fill=BLAU)
linie([(740, 921), (780, 921)], BLAU, 5)
linie([(760, YB), (760, 921)], BLAU)
linie([(760, 960), (760, Y0)], BLAU)
punkt(760, Y0)
t(790, 935, "Z 3,3 V", FK, BLAU, "lm")
linie([(880, YB), (880, 930)], BLAU)
linie([(860, 930), (900, 930)], BLAU, 5)
linie([(860, 950), (900, 950)], BLAU, 5)
linie([(880, 950), (880, Y0)], BLAU)
punkt(880, Y0)
t(910, 945, "10 nF", FK, BLAU, "lm")
z.rectangle((940, YB - 18, 1040, YB + 18), outline=BLAU, width=4, fill=WEISS)
t(990, YB - 30, "R 2,2 kΩ 0,5 W", FK, BLAU, "mb")

# ---- GX16 ----------------------------------------------------------------------------
z.rounded_rectangle((1200, 170, 1300, 1190), radius=30, outline=HELL, width=4, fill=(236, 236, 236))
t(1250, 140, "GX16", FG, anker="mb")
t(1250, 1198, "5-polig", FK, anker="mt")
for y, n in [(Y24, "4"), (YC, "5"), (YA, "1"), (YB, "2"), (Y0, "3")]:
    z.ellipse((1236, y - 14, 1264, y + 14), outline=TEXT, width=3, fill=WEISS)
    t(1250, y, n, FK, anker="mm")

# ---- Pult: Not-Aus S1 ----------------------------------------------------------------
linie([(1264, Y24), (1500, Y24)], ROT)
linie([(1264, YC), (1500, YC)], ROT)
linie([(1264, YA), (1620, YA)], SCHW)
linie([(1264, YB), (1520, YB)], BLAU)
linie([(1264, Y0), (1850, Y0)], SCHW)

# Quittieren S2 (blau, Schliesser)
linie([(1500, Y24), (1500, 280)], ROT)
schliesser(1500, 280, 420, BLAU)
linie([(1500, 420), (1500, YC)], ROT)
punkt(1500, YC, ROT)
t(1392, 330, "S2 blau", FK, BLAU, "lm")
t(1392, 356, "Quittieren", FK, BLAU, "lm")
t(1392, 382, "Schliesser", FK, BLAU, "lm")

# S1 Not-Aus: Kanal 1 (Spule) und Kanal 2 (PF3)
oeffner(1620, YA, 880, SCHW)
linie([(1620, 880), (1620, Y0)], SCHW)
punkt(1620, Y0)
t(1650, 760, "S1 Kanal 1", FK, anker="lm")
t(1650, 786, "Öffner 11-12", FK, HELL, "lm")
t(1650, 812, "trennt Spule K1", FK, HELL, "lm")
oeffner(1520, YB, 960, BLAU)
linie([(1520, 960), (1520, Y0)], BLAU)
punkt(1520, Y0)
t(1392, 930, "S1 Kanal 2", FK, BLAU, "lm")
t(1392, 956, "Öffner 21-22", FK, BLAU, "lm")
t(1392, 1176, "S1 = Pilztaster Sweideer LA155A,", FK, ORANGE)
t(1392, 1202, "2 Öffner, beide gemessen", FK, ORANGE)

# Optokoppler und ESP32
linie([(1500, YC), (1700, 455)], ROT) if False else linie([(1500, YC), (1600, YC), (1600, 455), (1700, 455)], ROT)
z.rectangle((1700, 410, 1900, 500), outline=TEXT, width=4, fill=WEISS)
t(1800, 436, "Optokoppler PC817", FK, anker="mm")
t(1800, 468, "Eingang 3,6–30 V", FK, HELL, "mm")
linie([(1880, 500), (1880, Y0)], SCHW)
punkt(1880, Y0)
linie([(1800, 500), (1800, 560)], GRUEN)
z.rectangle((1700, 560, 1860, 640), outline=GRUEN, width=4, fill=WEISS)
t(1780, 585, "ESP32 GPIO 36", FK, GRUEN, "mm")
t(1780, 615, "Pull-up 10 kΩ", FK, HELL, "mm")
t(1780, 530, "«H unter Spannung»", FK, GRUEN, "rm")

# ---- Beschreibung --------------------------------------------------------------------
y = 1290
t(40, y, "So arbeitet die Schaltung", FG)
zeilen = [
    "1. Einschalten: Netz an, Not-Aus entriegelt. K1 ist abgefallen, C ist stromlos. Der Arm bekommt keine Motorspannung.",
    "2. Quittieren: S2 drücken. +24 V fliesst über F3, S2, Pin 5 und PTC in die Spule (85), von dort über Pin 1, S1 Kanal 1 und Pin 3 nach 0 V. K1 zieht an. S2 speist nur H, nie C.",
    "3. Halten: Der Arbeitskontakt 30–87 legt +24 V auf C. Über D3 geht der Haltestrom von C nach H in die Spule. S2 kann losgelassen werden. Der Octopus hängt nur an C.",
    "4. Not-Aus: S1 öffnet beide Kanäle. Kanal 1 trennt die Spule von 0 V, K1 fällt ab, C wird stromlos. Auch bei gedrücktem S2 bleibt C stromlos, weil D3 von H nach C sperrt. Kanal 2 öffnet PF3, die Firmware meldet Alarm.",
    "5. Wiederanlauf: Pilz entriegeln schliesst S1, K1 bleibt abgefallen. Nur ein neuer Druck auf S2 schaltet die Motorspannung wieder ein (R3 entlädt C; ein sehr schnelles Entriegeln kann das noch umgehen, siehe Restrisiken).",
    "6. Stecker gezogen oder Ader gebrochen (Pin 1, 3): Spule stromlos, Motorspannung aus. Ader Pin 2: Alarm über PF3 (Pull-up und Invertierung $14 prüfen). R 2,2 kΩ, Z 3,3 V und 10 nF schützen PF3 vor 24 V bei Aderschluss.",
]

yy = y + 52
for s_ in zeilen:
    for l_ in umbruch(s_):
        t(40, yy, l_, F)
        yy += 34
    yy += 6
y2 = yy + 14
t(40, y2, "Offen / zu prüfen", FG)
offen = [
    "• Freigabe nur nach Tests: Entriegel-Test (Pilz 10-mal so schnell wie möglich entriegeln, C mitlesen: K1 darf nie ohne S2 anziehen; sonst R3 verkleinern, z. B. 680 Ω bei 1 W), Zeitkonstante von C und Anzugsspannung messen, Schlüsseltest (Not-Aus und S2 zugleich: C bleibt 0 V, regelmässig wiederholen wegen D3 durchlegiert), Einschalttest (K1 darf ohne S2 nie anziehen).",
    "• Restrisiken: S2 klemmt oder Schluss Pin 4/5 (K1 zieht ohne Quittieren an); schnelles Entriegeln vor dem Entladen von C; R3 offen bringt das unbemerkt zurück; Rückspeisung eines fallenden Gelenks (TVS-Wert messen); Haltespannung hängt am Motorstrang (Einbruch lässt K1 abfallen); D3 durchlegiert unbemerkt; Schluss Pin 1 gegen 3 im Kabel überbrückt Kanal 1; nur ein Kontakt, verschweisst unbemerkt.",
    "• Messen: Spulenwiderstand, Anzug und Abfall, Abfallzeit, Motor- und Einschaltstrom, JD2912-Kontakt bei 24 V DC. Octopus: getrennte Board- und Motor-Power-Eingänge am Schaltplan prüfen. Optional: Rückmeldung C an einen Reserve-Eingang, K2 nur nach Test. Nicht zertifiziert, nur beaufsichtigter Betrieb.",
]

for s_ in offen:
    for l_ in umbruch(s_):
        t(40, yy, l_, F)
        yy += 34
    yy += 6

Path(__file__).resolve().parents[1].joinpath("schema").mkdir(exist_ok=True)
ziel = Path(__file__).resolve().parents[1] / "schema" / "notaus-selbsthaltung.png"
bild.save(ziel)
print(ziel)
