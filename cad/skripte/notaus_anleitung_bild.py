"""Einfache Skizze: Not-Aus-Block 2 an A0 (Ausgabe docs/schema/notaus-anschluss.png). Nur Pillow."""
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

OUT = Path(__file__).resolve().parents[2] / "docs" / "schema" / "notaus-anschluss.png"
W, H = 1500, 1000
im = Image.new("RGB", (W, H), "white"); d = ImageDraw.Draw(im)
F = lambda s, b=False: ImageFont.truetype("arialbd.ttf" if b else "arial.ttf", s)
ORANGE, VIOLET, BLACK, RED, GREY = (235, 120, 0), (130, 0, 170), (20, 20, 20), (210, 0, 0), (90, 90, 90)

def wire(pts, col, w=12):
    d.line(pts, fill=col, width=w, joint="curve")
    for p in (pts[0], pts[-1]):
        d.ellipse([p[0] - w, p[1] - w, p[0] + w, p[1] + w], fill=col)

def badge(x, y, n, col):
    d.ellipse([x - 28, y - 28, x + 28, y + 28], fill=col)
    d.text((x - 11, y - 22), str(n), fill="white", font=F(44, True))

d.text((50, 30), "Not-Aus: Block 2 an A0 (alles stromlos, USB ab)", fill="black", font=F(48, True))

# Taster von unten
d.rounded_rectangle([60, 170, 560, 800], 24, outline=GREY, width=5)
d.text((90, 185), "Taster von unten", fill=GREY, font=F(32))
for x0, name, sub, fill in ((100, "Block 1", "Strom", (215, 215, 215)),
                            (340, "Block 2", "Signal (neu)", (60, 60, 60))):
    d.rounded_rectangle([x0, 280, x0 + 180, 740], 14, fill=fill, outline=BLACK, width=4)
    d.text((x0, 235), name, fill=BLACK, font=F(34, True))
    d.text((x0 + 5, 748), sub, fill=BLACK, font=F(26))
    for y in (350, 670):
        d.ellipse([x0 + 50, y - 38, x0 + 130, y + 38], fill=(190, 200, 215), outline=BLACK, width=4)
d.text((105, 440), "oben:\nvon F2\n\nunten:\nzum VIN", fill=BLACK, font=F(28))

# Shield
d.rounded_rectangle([1050, 250, 1450, 780], 20, fill=(235, 245, 235), outline=BLACK, width=5)
d.text((1085, 270), "CNC-Shield", fill=BLACK, font=F(40, True))
pins = {"5V": 350, "A0": 480, "GND": 640}
for name, y in pins.items():
    d.ellipse([1034, y - 14, 1062, y + 14], fill=BLACK)
d.text((1085, 330), "5V", fill=ORANGE, font=F(40, True))
d.text((1085, 460), "A0  (steht \"Abort\")", fill=VIOLET, font=F(36, True))
d.text((1085, 620), "GND", fill=BLACK, font=F(40, True))

# Kabel
wire([(390, 350), (1048, 350)], ORANGE)                       # Block 2 oben -> 5V
wire([(390, 670), (760, 670), (760, 480), (1048, 480)], VIOLET)  # Block 2 unten -> A0
# Widerstand von A0 nach GND
wire([(930, 480), (930, 530)], VIOLET)
d.rectangle([900, 530, 960, 620], fill=(235, 215, 170), outline=BLACK, width=4)
for i, c in enumerate(((120, 70, 20), (0, 0, 0), (210, 0, 0))):
    d.rectangle([908 + i * 16, 530, 916 + i * 16, 620], fill=c)
wire([(930, 620), (930, 640), (1048, 640)], BLACK)
d.ellipse([918, 468, 942, 492], fill="black")
d.text((985, 530), "Widerstand 1 kΩ", fill=BLACK, font=F(28, True))
d.text((985, 570), "braun-schwarz-rot", fill=GREY, font=F(22))

badge(600, 300, 1, ORANGE); d.text((650, 290), "Kabel 1: oben nach 5V", fill=ORANGE, font=F(32, True))
badge(520, 720, 2, VIOLET); d.text((570, 705), "Kabel 2: unten nach A0", fill=VIOLET, font=F(32, True))
badge(850, 575, 3, BLACK)
d.text((640, 790), "3: Widerstand, ein Bein an A0, das andere an GND", fill=BLACK, font=F(30, True))

d.rounded_rectangle([60, 850, 1450, 975], 16, fill=(245, 245, 235), outline=GREY, width=3)
d.text((85, 862), "Kontrolle (USB an, Netzteil aus), Multimeter 20 V DC zwischen A0 und GND:", fill=BLACK, font=F(30, True))
d.text((85, 905), "Pilz nicht gedrückt:  ca. 5 V        Pilz gedrückt:  ca. 0 V", fill=BLACK, font=F(34, True))
d.text((85, 945), "Lage von 5V, A0 und GND: Beschriftung am Shield prüfen. Beide Schrauben nur desselben Blocks verwenden.", fill=GREY, font=F(24))
im.save(OUT); print("geschrieben:", OUT)
