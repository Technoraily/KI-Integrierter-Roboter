"""Erklärbild Kabel-Uhrfeder J1 in 3 Schritten + Seitenansicht (04.12.2026)."""
import math
from PIL import Image, ImageDraw, ImageFont
W, H = 2200, 1250
im = Image.new("RGB", (W, H), "white"); d = ImageDraw.Draw(im)
def f(s):
    try: return ImageFont.truetype("arial.ttf", s)
    except Exception: return ImageFont.load_default()
F, FB, FS = f(30), f(40), f(26)
DG, GE, RO, BL, GR = (60, 60, 60), (225, 170, 0), (200, 50, 50), (40, 110, 210), (235, 235, 235)
d.text((40, 20), "So funktioniert die Kabel-Uhrfeder (von oben in die runde Dose geschaut)", fill=DG, font=FB)
R_IN, R_OUT = 60, 210
L = 2 * math.pi * 1.5 * (R_IN + R_OUT) / 2      # feste Bandlänge

def spirale(cx, cy, dreh_deg, titel, text):
    # Dose (dreht mit der Säule), Markierung rot
    d.ellipse([cx - R_OUT - 12, cy - R_OUT - 12, cx + R_OUT + 12, cy + R_OUT + 12], outline=DG, width=6)
    a = math.radians(-90 + dreh_deg)
    d.ellipse([cx + (R_OUT + 12) * math.cos(a) - 14, cy + (R_OUT + 12) * math.sin(a) - 14,
               cx + (R_OUT + 12) * math.cos(a) + 14, cy + (R_OUT + 12) * math.sin(a) + 14], fill=RO)
    # Zapfen fest, Markierung blau oben
    d.ellipse([cx - R_IN, cy - R_IN, cx + R_IN, cy + R_IN], fill=GR, outline=DG, width=5)
    d.ellipse([cx - 12, cy - R_IN - 12, cx + 12, cy - R_IN + 12], fill=BL)
    # Spirale: startet am Zapfen oben (Winkel -90), endet an der Dosenwand bei der roten Marke
    # Anzahl Windungen so, dass die Länge gleich bleibt: n = L / (pi*(R_IN+R_OUT)) angenähert, plus Drehung
    n = 2.0 + dreh_deg / 360.0
    pexp = 2.0 ** (dreh_deg / 160.0)
    pts = []
    for i in range(400):
        t = i / 399
        w = -90 + 360 * n * t
        r = R_IN + 6 + (R_OUT - R_IN - 12) * t ** pexp
        pts.append((cx + r * math.cos(math.radians(w)), cy + r * math.sin(math.radians(w))))
    d.line(pts, fill=GE, width=12)
    tw = d.textlength(titel, font=F)
    d.text((cx - tw / 2, cy - R_OUT - 90), titel, fill=DG, font=F)
    yy = cy + R_OUT + 40
    for z in text.split("\n"):
        tw = d.textlength(z, font=FS); d.text((cx - tw / 2, yy), z, fill=DG, font=FS); yy += 34

spirale(360, 420, -160, "1. Säule nach links gedreht", "Band liegt locker\naussen an der Dose")
spirale(1100, 420, 0, "2. Säule in der Mitte", "Band liegt in der Mitte\n(2 Runden)")
spirale(1840, 420, 160, "3. Säule nach rechts gedreht", "Band wickelt sich enger\num den Zapfen")
# Legende
y = 820
d.ellipse([60, y, 88, y + 28], fill=RO); d.text((100, y - 2), "rote Marke: Dose, dreht mit der Säule", fill=DG, font=FS)
d.ellipse([60, y + 45, 88, y + 73], fill=BL); d.text((100, y + 43), "blaue Marke: Zapfen der Basis, steht still", fill=DG, font=FS)
d.line([(60, y + 105), (88, y + 105)], fill=GE, width=12); d.text((100, y + 88), "gelb: flaches Kabelband (einzelne Adern nebeneinander)", fill=DG, font=FS)
d.text((60, y + 150), "Das Band ist immer gleich lang. Es wird nur enger oder weiter gewickelt, nie in sich verdreht.", fill=BL, font=F)
d.text((60, y + 195), "Wie ein Band um einen Bleistift in einem Becher: Becher drehen -> Band wickelt sich auf oder ab.", fill=DG, font=FS)
# Seitenansicht klein rechts unten
x0, y0 = 1560, 830
d.text((x0, y0 - 10), "Wo im Roboter (von der Seite):", fill=DG, font=FS)
d.rectangle([x0 + 40, y0 + 230, x0 + 560, y0 + 330], fill=(70, 70, 70)); d.text((x0 + 200, y0 + 265), "Basis (fest)", fill="white", font=FS)
d.rectangle([x0 + 270, y0 + 120, x0 + 330, y0 + 330], fill=GR, outline=DG, width=3)          # Zapfen
d.rectangle([x0 + 150, y0 + 115, x0 + 450, y0 + 205], outline=DG, width=4)                   # Dose
d.text((x0 + 460, y0 + 140), "Dose im\nSäulenboden", fill=DG, font=FS)
d.line([(x0 + 335, y0 + 160), (x0 + 440, y0 + 160)], fill=GE, width=10)
d.line([(x0 + 440, y0 + 160), (x0 + 440, y0 + 60)], fill=GE, width=10)
d.text((x0 + 455, y0 + 40), "zum Arm", fill=DG, font=FS)
d.line([(x0 + 300, y0 + 330), (x0 + 300, y0 + 380)], fill=GE, width=10)
d.text((x0 + 320, y0 + 350), "von der Steuerung", fill=DG, font=FS)
im.save(r"C:\Claude\KI-Integrierter Roboter\cad\renders\erklaerung_kabel_uhrfeder.png")
