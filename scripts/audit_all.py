import sys, os, importlib.util
from pathlib import Path
from playwright.sync_api import sync_playwright

sys.path.insert(0, r"C:\Users\rockd\Downloads\Antigravity\motion\AI Video Editor")
import check_safe_padding as csp

root = Path(r"c:\Users\rockd\Downloads\promote\trickces-live-reel")
top_html = (root / "compositions" / "top-motion.html").read_text(encoding="utf-8")
cap_html = (root / "compositions" / "captions.html").read_text(encoding="utf-8")

# 1. Audit top-motion safe padding across sample beats
wrapped_top = csp.wrap_comp_html(top_html)
tmp_top = root / "_tmp_audit_top.html"
tmp_top.write_text(wrapped_top, encoding="utf-8")

wrapped_cap = csp.wrap_comp_html(cap_html)
tmp_cap = root / "_tmp_audit_cap.html"
tmp_cap.write_text(wrapped_cap, encoding="utf-8")

issues = 0
with sync_playwright() as p:
    browser = p.chromium.launch(channel="chrome")
    page = browser.new_page(viewport={"width": 1080, "height": 1920, "device_scale_factor": 1})
    page.goto(tmp_top.as_uri(), wait_until="load")
    page.evaluate("document.fonts.ready")
    page.wait_for_timeout(300)
    for t in [1.5, 9.5, 19.5, 25.0, 31.5, 39.5, 47.0]:
        page.evaluate(f"window.__timelines['top-motion'].seek({t})")
        page.wait_for_timeout(50)
        res = page.evaluate(csp.JS_AUDIT, {"minPadX": 24, "minPadY": 8})
        if res:
            print(f"TOP ISSUE @ {t}s:", res)
            issues += len(res)
    print(f"TOP_PADDING_ISSUES: {issues}")

    # 2. Check every caption group stays single line and within .cap-stage
    page.goto(tmp_cap.as_uri(), wait_until="load")
    page.wait_for_timeout(300)
    wraps = []
    for gid in range(26):
        res = page.evaluate(f"""() => {{
            const g = document.querySelector('#cap-{gid}');
            const box = g.querySelector('.cap-text');
            const prevVis = g.style.visibility;
            const prevOp = g.style.opacity;
            g.style.visibility = 'visible'; g.style.opacity = '1';
            const r = box.getBoundingClientRect();
            const spans = [...box.querySelectorAll('.cw')];
            const tops = new Set(spans.map(s => Math.round(s.getBoundingClientRect().top / 10)));
            return {{ gid: {gid}, h: Math.round(r.height), w: Math.round(r.width), lines: tops.size, text: box.innerText }};
        }}""")
        if res["lines"] > 1 or res["h"] > 95:
            wraps.append(res)
    print("CAPTION_WRAPS:", wraps)
    browser.close()

tmp_top.unlink(missing_ok=True)
tmp_cap.unlink(missing_ok=True)
