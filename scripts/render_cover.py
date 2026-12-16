from pathlib import Path
from playwright.sync_api import sync_playwright

proj = Path(r"c:\Users\rockd\Downloads\promote\trickces-live-reel")
out = Path(r"c:\Users\rockd\Downloads\promote\video_cover_1080x1920.jpg")
with sync_playwright() as p:
    b = p.chromium.launch(channel="chrome")
    page = b.new_page(viewport={"width": 1080, "height": 1920, "device_scale_factor": 1})
    page.goto((proj / "cover.html").as_uri(), wait_until="networkidle")
    page.evaluate("document.fonts.ready")
    page.screenshot(path=str(out), type="jpeg", quality=94)
    b.close()
print("COVER_SAVED:", out, out.stat().st_size)
