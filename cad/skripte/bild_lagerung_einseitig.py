"""Erklärbild: Rad einseitig gehalten (fliegend) gegen beidseitig gehalten. Von oben gesehen."""
from PIL import Image, ImageDraw, ImageFont

F = ImageFont.truetype("C:/Windows/Fonts/arialbd.ttf", 26)
f = ImageFont.truetype("C:/Windows/Fonts/arial.ttf", 22)
W, H = 1600, 760
im = Image.new("RGB", (W, H), "white")
d = ImageDraw.Draw(im)
d.text((30, 20), "Wie wird das Riemenrad gehalten? (von oben gesehen, Schulter rechte Seite)", font=F, fill="black")


def bild(x0, titel, aussen, breite_txt, gut):
    d.text((x0, 80), titel, font=F, fill="black")
    # Arm-Fuss (Mitte), Platte, Rad, Schale
    d.rectangle([x0, 160, x0 + 90, 560], fill=(235, 233, 228), outline="black")
    d.text((x0 + 8, 340), "Arm", font=f, fill="black")
    d.rectangle([x0 + 110, 150, x0 + 150, 570], fill=(90, 90, 95), outline="black")      # tragende Platte 8 mm
    d.text((x0 + 95, 580), "tragende\nPlatte", font=f, fill="black")
    d.rectangle([x0 + 150, 345, x0 + 330, 375], fill=(175, 178, 182), outline="black")   # Stahlachse
    d.rectangle([x0 + 190, 230, x0 + 240, 490], fill=(30, 150, 70), outline="black")     # Rad 1
    d.rectangle([x0 + 255, 260, x0 + 300, 460], fill=(40, 110, 200), outline="black")    # Rad 2
    d.text((x0 + 180, 500), "Räder\n(drehen)", font=f, fill="black")
    if aussen:
        d.rectangle([x0 + 320, 150, x0 + 360, 570], fill=(90, 90, 95), outline="black")  # äussere Platte
        d.text((x0 + 300, 580), "zweite\nPlatte", font=f, fill="black")
        xs = x0 + 375
    else:
        xs = x0 + 345
    d.rectangle([xs, 140, xs + 14, 580], fill=(236, 234, 228), outline="black")         # Schale
    d.text((xs + 22, 300), "weisse\nSchale", font=f, fill="black")
    d.line([x0, 660, xs + 14, 660], fill="black", width=3)
    d.text((x0, 670), breite_txt, font=f, fill="black")
    d.text((x0, 115), gut, font=f, fill=(196, 64, 60) if "breiter" in gut else (30, 120, 60))


bild(60, "A: einseitig gehalten (Vorschlag)", False, "Wange so breit wie freigegeben (+2,5 mm)",
     "Achse steckt nur in EINER Platte – wie ein Velopedal")
bild(860, "B: beidseitig gehalten", True, "Wange je ca. 8 mm breiter",
     "Achse in ZWEI Platten – steifer, aber breiter")
im.save(r"C:\Claude\KI-Integrierter Roboter\cad\renders\erklaerung_lagerung_einseitig.png")
