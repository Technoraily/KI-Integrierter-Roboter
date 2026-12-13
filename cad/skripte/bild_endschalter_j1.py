"""Bild «Endschalter J1 anschliessen» (KW11 als Öffner an den X-Limit-Eingang des CNC-Shields).
    python cad/skripte/bild_endschalter_j1.py   ->   docs/schema/endschalter-j1-verdrahtung.png
"""
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
F = lambda g, fett=False: ImageFont.truetype("C:/Windows/Fonts/segoeuib.ttf" if fett else "C:/Windows/Fonts/segoeui.ttf", g)
W, H = 1500, 900
img = Image.new("RGB", (W, H), "white"); d = ImageDraw.Draw(img)
T = (30, 33, 40); BL = (40, 120, 220); SW = (60, 60, 60); RT = (200, 40, 40); GR = (30, 150, 80)
d.text((W // 2, 40), "Endschalter J1 (KW11) als Öffner an den X-Eingang des CNC-Shields", font=F(34, True), fill=T, anchor="mm")

# Schalter links
d.rounded_rectangle((100, 260, 420, 460), 16, fill=(235, 235, 240), outline=T, width=4)
d.text((260, 300), "Mikroschalter KW11", font=F(26, True), fill=T, anchor="mm")
d.text((260, 335), "(von oben, Fahnen 1 · 3 · 2)", font=F(22), fill=(90, 95, 105), anchor="mm")
pins = {"COM": (160, 520, "1"), "NO": (260, 520, "3"), "NC": (360, 520, "2")}     # von oben gesehen, links nach rechts: Fahne 1, 3, 2 (Messung 13.12.)
for nm, (x, y, nr) in pins.items():
    d.rectangle((x - 8, 460, x + 8, y), fill=(150, 150, 150), outline=T, width=2)
    d.text((x, 438), nr + " · " + nm, font=F(24, True), fill=(T if nm != "NO" else (150, 150, 150)), anchor="mm")
d.text((260, 410), "frei lassen", font=F(18), fill=(150, 150, 150), anchor="mm")
d.line((100, 395, 420, 395), fill=(235, 235, 240))
# Rolle
d.ellipse((50, 330, 90, 370), outline=T, width=4); d.line((90, 350, 100, 350), fill=T, width=5)
d.text((30, 300), "Rolle", font=F(20), fill=T); d.text((30, 385), "(Halbmond drückt)", font=F(18), fill=T)

# Shield rechts
d.rounded_rectangle((900, 200, 1400, 640), 18, fill=(70, 130, 90), outline=T, width=4)
d.text((1150, 240), "CNC-Shield V3 auf dem Uno", font=F(26, True), fill="white", anchor="mm")
d.text((1150, 276), "Anschluss «X» (Endschalter)", font=F(22), fill="white", anchor="mm")
for nm, y in (("SIGNAL  (= Pin D9)", 380), ("GND", 480)):
    d.ellipse((930, y - 14, 958, y + 14), fill=(230, 200, 60), outline=T, width=3)
    d.text((980, y), nm, font=F(26, True), fill="white", anchor="lm")
d.text((1150, 580), "GRBL: X-Limit = D9, intern mit Pullup", font=F(20), fill="white", anchor="mm")

# Leitungen: COM -> GND, NC -> SIGNAL
d.line([(360, 520), (360, 620), (600, 620), (600, 380), (944, 380)], fill=RT, width=6)
d.line([(160, 520), (160, 700), (700, 700), (700, 480), (944, 480)], fill=(60, 60, 60), width=6)
d.text((200, 735), "schwarz: Fahne 1 (COM) → GND", font=F(24, True), fill=(60, 60, 60), anchor="lm")
d.text((300, 655), "rot: Fahne 2 (NC) → SIGNAL", font=F(24, True), fill=RT, anchor="lm")
# Kondensator
d.line((830, 380, 830, 422), fill=RT, width=4); d.line((810, 422, 850, 422), fill=T, width=5); d.line((810, 436, 850, 436), fill=T, width=5)
d.line((830, 436, 830, 480), fill=(60, 60, 60), width=4)
d.ellipse((822, 372, 838, 388), fill=RT); d.ellipse((822, 472, 838, 488), fill=(60, 60, 60))
d.text((830, 405), "", font=F(10), fill=T)
d.text((775, 440), "100 nF", font=F(20, True), fill=GR, anchor="rm")
d.text((775, 466), "(Stör-Filter, empfohlen)", font=F(16), fill=GR, anchor="rm")

# Unten Erklärung
y = 790
for t in ("Im Ruhezustand ist COM mit NC verbunden (Schalter geschlossen): Signal liegt auf GND = «nicht ausgelöst».",
          "Rolle gedrückt oder Kabel gebrochen: Verbindung offen, der Pullup zieht Signal hoch = «ausgelöst» (fail-safe).",
          "Dafür in GRBL $5 = 1 setzen (die J1-Seite macht das mit «J1-Voreinstellung», Haken «Öffner»)."):
    d.text((100, y), "• " + t, font=F(24), fill=T); y += 36
img.save(Path(__file__).resolve().parents[2] / "docs" / "schema" / "endschalter-j1-verdrahtung.png")
