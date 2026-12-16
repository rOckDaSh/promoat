import subprocess, pathlib
import numpy as np
from PIL import Image, ImageFilter
from rembg import remove, new_session
from playwright.sync_api import sync_playwright

scratch = pathlib.Path(r"C:\Users\rockd\.gemini\antigravity\brain\77977de2-159c-4cf8-9a41-afd03e61475d\scratch")
proj = pathlib.Path(r"c:\Users\rockd\Downloads\promote\rockdash-live-reel")
out_dir = pathlib.Path(r"c:\Users\rockd\Downloads\promote")
vid = proj / "assets" / "presenter.mp4"
sess = new_session("u2net")

def clean_person_cutout(im_rgb: Image.Image) -> Image.Image:
    cut = remove(im_rgb.convert("RGBA"), session=sess)
    arr = np.array(cut, dtype=np.float32)
    r, g, b, a = arr[:, :, 0], arr[:, :, 1], arr[:, :, 2], arr[:, :, 3]

    # Tighter threshold + 2.5px inward trim + smooth AA feather
    a_hard = np.clip((a - 132.0) * (255.0 / 112.0), 0.0, 255.0)
    a_img = Image.fromarray(a_hard.astype(np.uint8), mode="L")
    a_eroded = a_img.filter(ImageFilter.MinFilter(5))
    a_clean = np.asarray(a_eroded.filter(ImageFilter.GaussianBlur(1.05)), dtype=np.float32)

    # Outer 8px rim band around hair/ears/collar
    a_deep = np.asarray(a_eroded.filter(ImageFilter.MinFilter(17)), dtype=np.float32)
    rim_band = (a_clean > 0) & (a_deep < 248)

    h = arr.shape[0]
    upper = np.zeros_like(rim_band)
    upper[:int(h * 0.60), :] = True

    lum = 0.299 * r + 0.587 * g + 0.114 * b
    skin_guard = ((r - b) > 22) & (r > 120)

    # Remove all cyan/blue/white studio LED spill along hair contour
    cool_rim = rim_band & upper & (~skin_guard) & ((b >= r - 8) | (lum > 68))
    strength = np.clip((255.0 - a_deep) / 255.0, 0.0, 1.0)
    target_r = np.minimum(r, 38.0) + 16.0 * strength
    target_g = np.minimum(g, 22.0)
    target_b = np.minimum(b, 22.0)

    blend = np.where(cool_rim, np.clip((lum - 38.0) / 70.0, 0.50, 0.98), 0.0)
    r = r * (1.0 - blend) + target_r * blend
    g = g * (1.0 - blend) + target_g * blend
    b = b * (1.0 - blend) + target_b * blend

    # Suppress remaining blue > max(R, G) on jacket & edge band
    non_skin_rim = rim_band & (~skin_guard)
    max_rg = np.maximum(r, g)
    b = np.where(non_skin_rim, np.minimum(b, max_rg * 0.88), b)

    # Decontaminate bright rim on ear/side of face where white wall bled into AA edge
    tight_edge = (a_clean > 0) & (a_clean < 225)
    ear_fringe = tight_edge & upper & (lum > 145)
    r = np.where(ear_fringe, r * 0.72 + 22.0, r)
    g = np.where(ear_fringe, g * 0.62 + 8.0, g)
    b = np.where(ear_fringe, b * 0.58 + 8.0, b)

    out = np.stack([np.clip(r, 0, 255), np.clip(g, 0, 255), np.clip(b, 0, 255), np.clip(a_clean, 0, 255)], axis=2).astype(np.uint8)
    return Image.fromarray(out, mode="RGBA")

samples = [
    ("1.5",  "preview_sample_1.png", "BRAND RULES",  "تحذير قبل اختيار اسم مشروعك", "اسم البراند <span class='sem-crimson'>الغلط</span> بيكلفك", "سنين تصحيح وميزانية تسويق ضايعة!", "rd-beat0-wrong-brand.png", "اسم البراند <span class='hl-c'>الغلط</span> بيكلفك <span class='hl-g'>سنين</span> تصحيح", "5 شروط تحمي مشروعك ✓"),
    ("13.5", "preview_sample_2.png", "RULE 01 / 05", "الشرط الأول · 01 MEMORABLE",  "اسم <span class='sem-gold'>يعلّق</span> من أول مرة",      "وله قصة حقيقية وراءه!",          "rd-beat1-memorable.png",   "<span class='hl-g'>يعلّق</span> من أول مرة زي <span class='hl-c'>Trickces</span>", "TRICK + SUCCESS = TRICKCES"),
    ("25.0", "preview_sample_3.png", "RULE 03 / 05", "الشرط الثالث · 03 SHORT & EASY", "يكون <span class='sem-crimson'>قصير</span> وسهل النطق", "خفيف على اللسان وأي حد يكتبه صح!", "rd-beat3-short-mic.png",   "زي <span class='hl-g'>Nike</span> <span class='hl-c'>Uber</span> <span class='hl-m'>Zain</span>", "NIKE · UBER · ZAIN ✓"),
]

HTML_TMPL = r"""<!doctype html>
<html lang="ar" dir="rtl">
<head>
<meta charset="UTF-8" />
<style>
  @font-face {{ font-family: 'Cairo'; src: url('{FONT_CAIRO}') format('truetype'); font-weight: 300 900; }}
  * {{ box-sizing: border-box; margin: 0; padding: 0; }}
  html, body, #root {{ width: 1080px; height: 1920px; overflow: hidden; background: #060203; color: #fff; font-family: 'Cairo', sans-serif; direction: rtl; position: relative; }}
  .bg-crimson {{
    position: absolute; inset: 0; z-index: 1;
    background:
      radial-gradient(ellipse 96% 62% at 50% 24%, rgba(182, 16, 30, 0.68) 0%, rgba(112, 8, 16, 0.40) 44%, rgba(6, 2, 3, 0.98) 84%),
      radial-gradient(circle 540px at 50% 56%, rgba(216, 30, 43, 0.24) 0%, transparent 74%);
  }}
  .bg-rays {{
    position: absolute; inset: 0; z-index: 2;
    background: repeating-conic-gradient(from -90deg at 50% 48%, rgba(255,255,255,0.036) 0deg 6deg, transparent 6deg 14deg);
    -webkit-mask-image: radial-gradient(ellipse 84% 72% at 50% 46%, #000 18%, transparent 90%);
  }}
  .code-tag {{ position: absolute; font-family: 'Consolas', monospace; font-weight: 800; color: rgba(255,255,255,0.09); z-index: 3; direction: ltr; }}
  .dots-tr {{ position: absolute; top: 146px; right: 44px; width: 52px; height: 52px; z-index: 3; opacity: 0.78; }}
  .dots-bl {{ position: absolute; bottom: 260px; left: 48px; width: 48px; height: 48px; z-index: 3; opacity: 0.50; }}
  .back-stage {{
    position: absolute; top: 215px; left: 72px; right: 72px; z-index: 6;
    display: flex; flex-direction: column; align-items: center; text-align: center; gap: 10px;
  }}
  .kicker {{ font-size: 24px; font-weight: 800; color: #e2ced0; letter-spacing: 0.04em; }}
  .h-main {{ font-size: 60px; font-weight: 900; line-height: 1.22; color: #F5A623; text-shadow: 0 8px 28px rgba(0,0,0,0.85); }}
  .h-sub {{ font-size: 32px; font-weight: 700; color: #ffffff; opacity: 0.96; text-shadow: 0 4px 18px rgba(0,0,0,0.85); }}
  .sem-crimson {{ display: inline-block; padding: 2px 24px 6px; margin: 0 8px; border-radius: 16px; background: #D81E2B; color: #fff; border: 2px solid #FF5A65; }}
  .sem-gold {{ display: inline-block; padding: 2px 24px 6px; margin: 0 8px; border-radius: 16px; background: rgba(245,166,35,0.16); color: #F5A623; border: 2px solid #F5A623; }}
  .bg-art {{
    position: absolute; top: 430px; right: 12px; width: 420px; height: 420px; z-index: 7;
    opacity: 0.94; filter: drop-shadow(0 20px 44px rgba(0,0,0,0.85)); object-fit: contain;
  }}
  .bg-badge-left {{
    position: absolute; top: 565px; left: 56px; z-index: 7;
    padding: 14px 24px; border-radius: 18px;
    background: rgba(18, 4, 7, 0.88); border: 2px solid rgba(245, 166, 35, 0.55);
    font-size: 24px; font-weight: 800; color: #F5A623; direction: ltr;
    box-shadow: 0 14px 32px rgba(0,0,0,0.65);
  }}
  .speaker-glow {{
    position: absolute; bottom: 160px; left: 50%; transform: translateX(-50%);
    width: 780px; height: 900px; z-index: 12; pointer-events: none;
    background: radial-gradient(ellipse 60% 55% at 50% 45%, rgba(216, 30, 43, 0.42) 0%, rgba(245, 166, 35, 0.14) 42%, transparent 72%);
  }}
  .presenter-cut {{
    position: absolute; left: 0; bottom: -210px; width: 1080px; height: 1580px;
    object-fit: cover; object-position: top center; z-index: 15;
    filter: contrast(1.04) saturate(1.03) drop-shadow(0 -10px 34px rgba(216, 30, 43, 0.34));
  }}
  .scrim-bot {{
    position: absolute; bottom: 0; left: 0; right: 0; height: 520px; z-index: 20;
    background: linear-gradient(0deg, #060203 28%, rgba(16, 4, 6, 0.88) 58%, rgba(6, 2, 3, 0) 100%);
  }}
  .top-bar {{ position: absolute; top: 148px; left: 68px; right: 68px; display: flex; justify-content: space-between; align-items: center; z-index: 30; }}
  .brand-pill {{ display: inline-flex; align-items: center; gap: 12px; padding: 10px 26px; border-radius: 999px; background: rgba(16,4,6,0.90); border: 1.5px solid rgba(245,166,35,0.48); direction: ltr; }}
  .brand-word {{ font-family: 'Segoe UI', sans-serif; font-size: 20px; font-weight: 800; letter-spacing: 0.16em; }}
  .step-pill {{ display: inline-flex; align-items: center; gap: 10px; padding: 10px 26px; border-radius: 999px; background: rgba(16,4,6,0.90); border: 1.5px solid rgba(216,30,43,0.58); direction: ltr; }}
  .step-dot {{ width: 10px; height: 10px; border-radius: 50%; background: #D81E2B; box-shadow: 0 0 12px #FF3B47; }}
  .step-code {{ font-family: 'Consolas', monospace; font-size: 21px; font-weight: 800; color: #F5A623; letter-spacing: 0.08em; }}
  #brand-rail-left {{
    position: absolute; left: 26px; top: 50%; transform: translateY(-50%);
    writing-mode: vertical-rl; direction: ltr; font-family: 'Consolas', monospace; font-size: 22px; font-weight: 700; letter-spacing: 0.20em;
    color: rgba(245, 166, 35, 0.92); z-index: 30; display: inline-flex; align-items: center; gap: 16px;
  }}
  #brand-rail-left::before, #brand-rail-left::after {{ content: ''; width: 2.5px; height: 44px; background: linear-gradient(180deg, transparent, #D81E2B, transparent); }}
  .cap-wrap {{ position: absolute; left: 90px; right: 90px; bottom: 295px; z-index: 35; display: flex; justify-content: center; }}
  .cap-text {{
    display: inline-flex; align-items: baseline; justify-content: center; gap: 12px;
    padding: 14px 30px; border-radius: 22px;
    background: rgba(10, 3, 5, 0.86); border: 1.8px solid rgba(245, 166, 35, 0.48);
    font-size: 38px; font-weight: 800; color: #fff; box-shadow: 0 16px 40px rgba(0,0,0,0.72);
  }}
  .hl-c {{ border-bottom: 4px solid #D81E2B; padding-bottom: 2px; font-weight: 900; }}
  .hl-g {{ color: #F5A623; border-bottom: 4px solid #F5A623; padding-bottom: 2px; font-weight: 900; }}
  .hl-m {{ color: #22C98A; border-bottom: 4px solid #22C98A; padding-bottom: 2px; font-weight: 900; }}
  .rd-footer {{ position: absolute; bottom: 165px; left: 0; right: 0; z-index: 32; display: flex; flex-direction: column; align-items: center; gap: 6px; direction: ltr; }}
  .rd-wordmark {{ font-family: 'Segoe UI', sans-serif; font-size: 34px; font-weight: 900; letter-spacing: 0.14em; color: rgba(255,255,255,0.22); -webkit-text-stroke: 1px rgba(255,255,255,0.42); }}
  .rd-url {{ font-family: 'Consolas', monospace; font-size: 18px; color: rgba(255,255,255,0.72); letter-spacing: 0.08em; }}
</style>
</head>
<body>
  <div id="root">
    <div class="bg-crimson"></div>
    <div class="bg-rays"></div>
    <div class="code-tag" style="top:310px;left:44px;font-size:38px;transform:rotate(-8deg);">&lt;/&gt;</div>
    <div class="code-tag" style="bottom:410px;right:48px;font-size:42px;transform:rotate(6deg);">&lt;/&gt;</div>
    <svg class="dots-tr" viewBox="0 0 60 60" fill="#FFFFFF"><circle cx="10" cy="10" r="3.5"/><circle cx="30" cy="10" r="3.5"/><circle cx="50" cy="10" r="3.5"/><circle cx="30" cy="30" r="3.5"/><circle cx="50" cy="30" r="3.5"/><circle cx="50" cy="50" r="3.5"/></svg>
    <svg class="dots-bl" viewBox="0 0 60 60" fill="#F5A623"><circle cx="10" cy="10" r="3.2"/><circle cx="10" cy="30" r="3.2"/><circle cx="30" cy="30" r="3.2"/><circle cx="10" cy="50" r="3.2"/><circle cx="30" cy="50" r="3.2"/><circle cx="50" cy="50" r="3.2"/></svg>
    <div class="back-stage"><div class="kicker">{KICKER}</div><div class="h-main">{HMAIN}</div><div class="h-sub">{HSUB}</div></div>
    <img class="bg-art" src="{ART_URI}" alt="" />
    <div class="bg-badge-left">{BADGE}</div>
    <div class="speaker-glow"></div>
    <img class="presenter-cut" src="{CUT_URI}" alt="" />
    <div class="scrim-bot"></div>
    <div class="top-bar">
      <div class="step-pill"><span class="step-dot"></span><span class="step-code">{STEP}</span></div>
      <div class="brand-pill">
        <svg width="32" height="32" viewBox="0 0 100 100" fill="none">
          <path d="M18 16 H56 C76 16 86 28 86 48 C86 68 74 80 54 80 H46" stroke="#D81E2B" stroke-width="14" stroke-linecap="round" stroke-linejoin="round"/>
          <path d="M16 32 H54 C64 32 70 38 70 47 C70 56 64 62 54 62 H28 L66 90" stroke="#FFFFFF" stroke-width="11" stroke-linecap="round" stroke-linejoin="round"/>
        </svg>
        <span class="brand-word">ROCKDASH</span>
      </div>
    </div>
    <div id="brand-rail-left">WWW.ROCKDASH.COM</div>
    <div class="cap-wrap"><div class="cap-text">{CAP}</div></div>
    <div class="rd-footer"><div class="rd-wordmark">ROCK DASH</div><div class="rd-url">WWW.ROCKDASH.COM</div></div>
  </div>
</body>
</html>"""

font_cairo = (proj / "assets" / "fonts" / "Cairo-Variable.ttf").as_uri()
with sync_playwright() as p:
    b = p.chromium.launch(channel="chrome")
    page = b.new_page(viewport={"width": 1080, "height": 1920, "device_scale_factor": 1})
    for ts, out_name, step, kicker, hmain, hsub, art_name, cap, badge in samples:
        raw_p = scratch / f"_d_raw_{ts}.png"
        if not raw_p.exists():
            subprocess.run(["ffmpeg", "-y", "-ss", ts, "-i", str(vid), "-frames:v", "1", str(raw_p)], check=True, capture_output=True)
        cut_p = scratch / f"_d_cut_clean_{ts}.png"
        clean_person_cutout(Image.open(raw_p)).save(cut_p)

        html = HTML_TMPL.format(
            FONT_CAIRO=font_cairo, STEP=step, KICKER=kicker, HMAIN=hmain, HSUB=hsub,
            ART_URI=(proj / "assets" / "visuals" / art_name).as_uri(),
            CUT_URI=cut_p.as_uri(), CAP=cap, BADGE=badge
        )
        tmp_h = scratch / f"_sample_{ts}.html"
        tmp_h.write_text(html, encoding="utf-8")
        page.goto(tmp_h.as_uri(), wait_until="networkidle")
        page.evaluate("document.fonts.ready")
        page.screenshot(path=str(out_dir / out_name), type="png")
        tmp_h.unlink(missing_ok=True)
        print("Clean sample saved:", out_dir / out_name)
    b.close()
