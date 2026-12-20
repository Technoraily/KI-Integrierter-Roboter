from playwright.sync_api import sync_playwright
import pathlib
with sync_playwright() as p:
    b = p.chromium.launch(channel="msedge", args=["--use-angle=d3d11", "--enable-gpu", "--ignore-gpu-blocklist", "--allow-file-access-from-files"])
    s = b.new_page(viewport={"width": 1600, "height": 1100})
    msgs = []
    s.on("console", lambda m: msgs.append(m.text))
    s.on("pageerror", lambda e: msgs.append(str(e)))
    s.goto(pathlib.Path("pult.html").resolve().as_uri())
    try:
        s.wait_for_function("window.fertig === true", timeout=45000)
        for n in ("oben", "haupt", "bediener", "rechts", "seite", "hinten"):
            s.evaluate(f"window.sicht('{n}')")
            s.screenshot(path=f"{n}.png")
        print("ok")
    finally:
        print(msgs[:8])
        b.close()
