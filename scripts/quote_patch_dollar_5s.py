import json
import os
import urllib.request
from pathlib import Path

SCRATCH = Path(r"C:\Users\rockd\.gemini\antigravity\brain\77977de2-159c-4cf8-9a41-afd03e61475d\scratch")
STATE = SCRATCH / "cta_adobe_quote_state.json"
st = json.loads(STATE.read_text(encoding="utf-8"))

BASE = "https://platform.promoat.ai/api/partner/v1"
KEY = os.environ["PROMOAT_API_KEY"].strip()

def upload_mp3(path: Path) -> str:
    data = path.read_bytes()
    init_req = urllib.request.Request(
        BASE + "/uploads",
        data=json.dumps({"content_type": "audio/mpeg", "bytes": len(data)}).encode("utf-8"),
        headers={"Authorization": "Bearer " + KEY, "Content-Type": "application/json"},
        method="POST",
    )
    up = json.loads(urllib.request.urlopen(init_req, timeout=60).read().decode())
    put_req = urllib.request.Request(
        up["upload_url"],
        data=data,
        headers={"Content-Type": up["headers"]["Content-Type"]},
        method="PUT",
    )
    urllib.request.urlopen(put_req, timeout=60).read()
    return up["file_url"]

patch_path = SCRATCH / "_patch_dollar_5s.mp3"
audio_url = upload_mp3(patch_path)

body = {
    "mode": "talking_head",
    "character_id": "9a762d15-642b-4ae7-8145-953678a0b523",
    "audio_url": audio_url,
    "first_frame_url": st["frame_url"],
    "video_idea": st["video_body"]["video_idea"],
    "scene_prompt": st["video_body"]["scene_prompt"],
    "resolution": "1080P",
    "use_dynamic_captions": False,
}

req = urllib.request.Request(
    BASE + "/videos/estimate",
    data=json.dumps(body).encode("utf-8"),
    headers={"Authorization": "Bearer " + KEY, "Content-Type": "application/json"},
    method="POST",
)
est = json.loads(urllib.request.urlopen(req, timeout=60).read().decode())
print(json.dumps(est, ensure_ascii=False, indent=2))

patch_state = {"patch_audio_url": audio_url, "video_body": body, "estimate": est}
(SCRATCH / "patch_dollar_5s_quote_state.json").write_text(json.dumps(patch_state, ensure_ascii=False, indent=2), encoding="utf-8")
