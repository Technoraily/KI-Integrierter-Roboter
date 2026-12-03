# Erklärbild J2-Bereich: was +90° / +73° vorn für die Reichweite auf dem Tisch heisst (03.12.2026).
import math
from PIL import Image, ImageDraw, ImageFont
L1, L2, H = 200.0, 250.0, 200.0          # Oberarm, Unterarm + Hand, Schulterhöhe (docs/parameter.md)
Z_ZIEL = 20.0                             # Gegenstand 20 mm über der Holzplatte


def reichweite(wmax):
    best = (0, None)
    for i in range(0, int(wmax * 10) + 1):
        w = math.radians(i / 10)
        ex, ez = L1 * math.sin(w), H + L1 * math.cos(w)
        dz = ez - Z_ZIEL
        if dz <= L2:
            x = ex + math.sqrt(L2 ** 2 - dz ** 2)
            if x > best[0]:
                best = (x, (w, ex, ez))
    return best


S = 1.25
W, Hh = 1500, 760
img = Image.new("RGB", (W, Hh), "white")
d = ImageDraw.Draw(img)
F = lambda s: ImageFont.truetype("C:/Windows/Fonts/arial.ttf", s)
FB = lambda s: ImageFont.truetype("C:/Windows/Fonts/arialbd.ttf", s)
OX, OY = 180, 660
p = lambda x, z: (OX + x * S, OY - z * S)
d.rectangle([p(-120, 0), p(560, -20)], fill=(190, 160, 120))
d.text(p(400, -5), "Tisch / Holzplatte", font=F(22), fill=(110, 80, 40))
d.rectangle([p(-70, 104), p(70, 0)], fill=(60, 62, 66))
d.rectangle([p(-40, 200), p(40, 104)], fill=(110, 112, 118))
for wmax, farbe, txt, dy in ((90, (30, 150, 70), "J2 bis +90°", 0), (73, (196, 64, 60), "J2 nur bis +73°", 1)):
    x, (w, ex, ez) = reichweite(wmax)
    pts = [p(0, H), p(ex, ez), p(x, Z_ZIEL)]
    d.line(pts, fill=farbe, width=9)
    for q in pts:
        d.ellipse([q[0] - 8, q[1] - 8, q[0] + 8, q[1] + 8], fill="black")
    d.line([p(0, -40 - 30 * dy), p(x, -40 - 30 * dy)], fill=farbe, width=4)
    d.text(p(x + 8, -28 - 30 * dy), f"{x:.0f} mm", font=FB(24), fill=farbe)
    d.text(p(ex + 15, ez + (18 if wmax < 90 else -10)), txt, font=FB(24), fill=farbe)
# Senkrecht = 0°
d.line([p(0, H), p(0, H + 180)], fill=(150, 150, 150), width=3)
d.text(p(8, H + 185), "0° = Oberarm senkrecht", font=F(22), fill=(110, 110, 110))
d.line([p(0, H), p(230, H)], fill=(150, 150, 150), width=2)
d.text(p(-130, H + 40), "+90° = waagrecht nach vorn", font=F(22), fill=(110, 110, 110))
d.text((760, 40), "Was heisst «J2 bis +90°»?", font=FB(32), fill="black")
for i, t in enumerate(["J2 = Schulter: kippt den Oberarm nach vorn/hinten.",
                       "0° steht er senkrecht, +90° liegt er waagrecht vorn.",
                       "",
                       "Wichtig ist das für Dinge, die weit vorn",
                       "auf dem Tisch liegen (hier 20 mm hoch):",
                       "Nur wenn der Oberarm flach nach vorn kippt,",
                       "kommt die Hand weit hinaus und trotzdem tief.",
                       "",
                       "Hinten (−50°) ist weniger wichtig:",
                       "J1 dreht den Arm um, dann ist hinten vorn."]):
    d.text((760, 95 + i * 36), t, font=F(25), fill="black")
img.save("C:/Claude/KI-Integrierter Roboter/cad/renders/j2_bereich_erklaerung.png")
print([round(reichweite(w)[0]) for w in (73, 80, 85, 90)])
