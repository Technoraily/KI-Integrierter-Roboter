"""PNG (freigestellt) -> JPEG auf #2e3442, auf den Inhalt zugeschnitten. Ausserhalb von Fusion ausführen (braucht Pillow)."""
import tempfile
from pathlib import Path
from PIL import Image
QUELLE = Path(tempfile.gettempdir()) / "anleitung_j2"          # aus anleitung_j2_bilder.py
ZIEL = Path(__file__).resolve().parents[2] / "docs/bauanleitung/quellen/saeule_j2/jpg"
ZIEL.mkdir(parents=True, exist_ok=True)
BG = (46, 52, 66)
BR, HO = 1600, 1100
bilder = sorted(QUELLE.glob("*.png"))
for p in bilder:
    im = Image.open(p).convert("RGBA")
    box = im.getchannel("A").point(lambda v: 255 if v > 8 else 0).getbbox()
    im = im.crop(box)
    f = min(BR * 0.92 / im.width, HO * 0.92 / im.height, 2.0)
    im = im.resize((round(im.width * f), round(im.height * f)), Image.LANCZOS)
    bg = Image.new("RGB", (BR, HO), BG)
    bg.paste(im, ((BR - im.width) // 2, (HO - im.height) // 2), im)
    bg.save(ZIEL / (p.stem + ".jpg"), quality=86, optimize=True, progressive=True)
print(len(bilder), "Bilder,", sum(x.stat().st_size for x in ZIEL.glob("*.jpg")) // 1024, "KB")
