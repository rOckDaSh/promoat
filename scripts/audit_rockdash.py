import sys
from pathlib import Path
from playwright.sync_api import sync_playwright
sys.path.insert(0, r"C:\Users\rockd\Downloads\Antigravity\motion\AI Video Editor")
from check_safe_padding import JS_AUDIT, wrap_comp_html

proj = Path(r"c:\Users\rockd\Downloads\promote\rockdash-live-reel")
out_cover = Path(r"c:\Users\rockd\Downloads\promote\video_cover_rockdash_1080x1920.jpg")
probe_top = proj / "__pad_probe_rd.html"
probe_cap = proj / "__cap_probe_rd.html"
issues_all = []
wraps = []

try:
    probe_top.write_text(wrap_comp_html((proj / "compositions" / "top-motion.html").read_text(encoding="utf-8")), encoding="utf-8")
    probe_cap.write_text(wrap_comp_html((proj / "compositions" / "captions.html").read_text(encoding="utf-8")), encoding="utf-8")
    with sync_playwright() as p:
        b = p.chromium.launch(channel="chrome")
        page = b.new_page(viewport={"width": 1080, "height": 1920, "device_scale_factor": 1})

        # 1. Cover render
        page.goto((proj / "cover.html").as_uri(), wait_until="networkidle")
        page.evaluate("document.fonts.ready")
        page.screenshot(path=str(out_cover), type="jpeg", quality=94)

        # 2. Top motion padding check
        page.goto(probe_top.as_uri(), wait_until="networkidle")
        page.evaluate("document.fonts.ready")
        for ts in [5.5, 15.5, 21.2, 26.8, 35.1, 43.2, 47.6]:
            page.evaluate(f"() => {{ window.__timelines['top-motion'].seek({ts}); }}")
            issues = page.evaluate(JS_AUDIT, {"minPadX": 24, "minPadY": 8})
            for it in issues:
                it["t"] = ts
                issues_all.append(it)

        # 3. Caption single-line wrap check
        page.goto(probe_cap.as_uri(), wait_until="networkidle")
        page.evaluate("document.fonts.ready")
        for gid in range(26):
            r = page.evaluate(f"""() => {{
                const g = document.querySelector('#cap-{gid}');
                const box = g.querySelector('.cap-text');
                g.style.visibility = 'visible'; g.style.opacity = '1';
                const br = box.getBoundingClientRect();
                const tops = new Set([...box.querySelectorAll('.cw')].map(s => Math.round(s.getBoundingClientRect().top / 15)));
                return {{ gid: {gid}, h: Math.round(br.height), w: Math.round(br.width), lines: tops.size, text: box.innerText }};
            }}""")
            if r["lines"] > 1 or r["h"] > 95:
                wraps.append(r)

        b.close()
finally:
    probe_top.unlink(missing_ok=True)
    probe_cap.unlink(missing_ok=True)

print("COVER_SAVED:", out_cover, out_cover.stat().st_size)
print("RD_PADDING_ISSUES:", len(issues_all), issues_all)
print("RD_CAPTION_WRAPS:", len(wraps), wraps)
