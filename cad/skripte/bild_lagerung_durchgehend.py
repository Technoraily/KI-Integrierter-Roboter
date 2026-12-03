"""Erklärbild: Achse geht durch beide tragenden Platten, Räder sitzen kurz daneben (von oben)."""
from PIL import Image, ImageDraw, ImageFont

F = ImageFont.truetype("C:/Windows/Fonts/arialbd.ttf", 26)
f = ImageFont.truetype("C:/Windows/Fonts/arial.ttf", 22)
im = Image.new("RGB", (1500, 720), "white")
d = ImageDraw.Draw(im)
d.text((30, 20), "So ist die Achse gehalten (von oben gesehen, ganze Schulter)", font=F, fill="black")
x0 = 200
# linke Platte, Arm, rechte Platte
d.rectangle([x0, 150, x0 + 40, 570], fill=(90, 90, 95), outline="black")
d.rectangle([x0 + 60, 170, x0 + 420, 550], fill=(235, 233, 228), outline="black")
d.text((x0 + 200, 190), "Arm", font=f, fill="black")
d.rectangle([x0 + 440, 150, x0 + 480, 570], fill=(90, 90, 95), outline="black")
# durchgehende Stahlachse
d.rectangle([x0 - 10, 345, x0 + 640, 375], fill=(175, 178, 182), outline="black")
# Räder rechts aussen
d.rectangle([x0 + 500, 230, x0 + 550, 490], fill=(30, 150, 70), outline="black")
d.rectangle([x0 + 565, 260, x0 + 610, 460], fill=(40, 110, 200), outline="black")
d.rectangle([x0 + 655, 140, x0 + 669, 580], fill=(236, 234, 228), outline="black")
d.text((x0 - 150, 600), "Platte links\n(hält die Achse)", font=f, fill="black")
d.text((x0 + 380, 600), "Platte rechts\n(hält die Achse)", font=f, fill="black")
d.text((x0 + 520, 500), "Räder", font=f, fill="black")
d.text((x0 + 680, 330), "Schale", font=f, fill="black")
# Masse
d.line([x0 + 20, 120, x0 + 460, 120], fill=(30, 120, 60), width=4)
d.text((x0 + 100, 85), "Achse gehalten über ca. 80 mm", font=f, fill=(30, 120, 60))
d.line([x0 + 480, 120, x0 + 640, 120], fill=(196, 64, 60), width=4)
d.text((x0 + 470, 85), "nur ca. 30 mm frei", font=f, fill=(196, 64, 60))
d.text((x0 + 760, 200), "Wie bei einem Auto-Rad:\ndie Achse ist zweifach gelagert,\ndas Rad sitzt kurz daneben.", font=f, fill="black")
im.save(r"C:\Claude\KI-Integrierter Roboter\cad\renders\erklaerung_lagerung_durchgehend.png")
