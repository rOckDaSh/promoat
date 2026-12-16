import os
import json, urllib.request, urllib.error, subprocess, os

KEY = os.environ["PROMOAT_API_KEY"]
BASE = "https://platform.promoat.ai/api/partner/v1"
MP3 = r"C:\Users\rockd\.gemini\antigravity\brain\77977de2-159c-4cf8-9a41-afd03e61475d\.user_uploaded\uploaded_media_1797114464840.mp3"

def req(path, method="GET", data_obj=None, ctype="application/json"):
    headers = {"Authorization": "Bearer " + KEY}
    data = None
    if data_obj is not None:
        headers["Content-Type"] = ctype
        data = json.dumps(data_obj).encode("utf-8") if isinstance(data_obj, (dict, list)) else data_obj
    r = urllib.request.Request(BASE + path, data=data, headers=headers, method=method)
    try:
        with urllib.request.urlopen(r, timeout=60) as resp:
            return resp.status, json.loads(resp.read().decode("utf-8"))
    except urllib.error.HTTPError as e:
        return e.code, json.loads(e.read().decode("utf-8"))

_, summary = req("/usage/summary")
print("LIVE BALANCE:", summary.get("credits_balance"))

with open(r"C:\Users\rockd\.gemini\antigravity\brain\77977de2-159c-4cf8-9a41-afd03e61475d\scratch\promoat_pending_quote.json", "r", encoding="utf-8") as f:
    pending = json.load(f)

# Split audio cleanly at sentence breaks:
slices = [
    ("clipA_0_16.48", 0.00, 16.48),
    ("clipB_16.48_27.26", 16.48, 27.26),
    ("clipC_27.26_35.36", 27.26, 35.36),
    ("clipD_35.36_48.43", 35.36, 48.43),
]
quotes = []
for name, s, e in slices:
    out = rf"C:\Users\rockd\.gemini\antigravity\brain\77977de2-159c-4cf8-9a41-afd03e61475d\scratch\{name}.mp3"
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-ss", str(s), "-to", str(e), "-i", MP3, "-c:a", "libmp3lame", "-b:a", "192k", out], check=True)
    with open(out, "rb") as f:
        ab = f.read()
    su, up = req("/uploads", "POST", ab, "audio/mpeg")
    body = {
        "mode": "talking_head",
        "character_id": pending["character_id"],
        "audio_url": up["file_url"],
        "first_frame_url": pending["frame_url"],
        "scene_prompt": "Static locked tripod medium close-up, waist-up seated behind the dark desk and laptop; keep background pegboard, glowing red-white RD logo, red code tag, and vertical wood slats 100% identical to opening frame; zero zoom, zero camera cut, natural subtle hand gestures.",
        "resolution": "1080P",
        "language": "arabic",
        "use_dynamic_captions": False
    }
    se, est = req("/videos/estimate", "POST", body)
    quotes.append({"name": name, "dur": round(e - s, 2), "audio_url": up["file_url"], "credits": est.get("credits_required"), "billed_s": est.get("billed_seconds"), "sufficient": est.get("sufficient_credits")})
    print(name, f"dur={e-s:.2f}s", "credits=", est.get("credits_required"), "billed_s=", est.get("billed_seconds"), "sufficient=", est.get("sufficient_credits"))

print("TOTAL 4-CLIP QUOTE:", sum(q["credits"] for q in quotes))
with open(r"C:\Users\rockd\.gemini\antigravity\brain\77977de2-159c-4cf8-9a41-afd03e61475d\scratch\promoat_4clip_quotes.json", "w", encoding="utf-8") as f:
    json.dump({"balance": summary.get("credits_balance"), "frame_url": pending["frame_url"], "character_id": pending["character_id"], "quotes": quotes}, f, ensure_ascii=False, indent=2)
