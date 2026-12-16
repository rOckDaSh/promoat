import os
import json, urllib.request, urllib.error, subprocess, os

KEY = os.environ["PROMOAT_API_KEY"]
BASE = "https://platform.promoat.ai/api/partner/v1"
OUT_MP3 = r"c:\Users\rockd\Downloads\promote\rule2_clean_yela2eek.mp3"

body = {
    "voice_id": "pv_20261210T213416Z-ogljq0ru0lhknjuj",
    "text": "تاني حاجة، Relevant، بيعبّر عن تخصصك عَشان العميل يِفْهَمَكْ وِيِلَائِيكْ بْسُرْعَة.",
    "language": "ar",
    "voice_settings": {
        "stability": 0.5,
        "similarity_boost": 0.85,
        "style": 0.25,
        "speed": 1.04
    }
}

r = urllib.request.Request(
    BASE + "/tts",
    data=json.dumps(body).encode("utf-8"),
    headers={"Authorization": "Bearer " + KEY, "Content-Type": "application/json"},
    method="POST"
)
with urllib.request.urlopen(r, timeout=60) as resp:
    res = json.loads(resp.read().decode("utf-8"))

print("TTS RESULT:", json.dumps(res, ensure_ascii=False))
subprocess.run(["curl.exe", "-L", "-f", "-s", "-S", "-o", OUT_MP3, res["audio_url"]], check=True)
print("SAVED:", OUT_MP3, "bytes=", os.path.getsize(OUT_MP3))

r2 = urllib.request.Request(BASE + "/usage/summary", headers={"Authorization": "Bearer " + KEY})
with urllib.request.urlopen(r2, timeout=30) as resp2:
    u = json.loads(resp2.read().decode("utf-8"))
print("REMAINING BALANCE:", u.get("credits_balance"))
