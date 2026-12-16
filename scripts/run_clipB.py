import os
import json, time, uuid, urllib.request, urllib.error, subprocess, os

KEY = os.environ["PROMOAT_API_KEY"]
BASE = "https://platform.promoat.ai/api/partner/v1"
MP3 = r"C:\Users\rockd\.gemini\antigravity\brain\77977de2-159c-4cf8-9a41-afd03e61475d\.user_uploaded\uploaded_media_1797114464840.mp3"
CLIP_MP3 = r"C:\Users\rockd\.gemini\antigravity\brain\77977de2-159c-4cf8-9a41-afd03e61475d\scratch\clipB_clean.mp3"
STATE_FILE = r"C:\Users\rockd\.gemini\antigravity\brain\77977de2-159c-4cf8-9a41-afd03e61475d\scratch\promoat_clipB_state.json"

subprocess.run(["ffmpeg", "-y", "-v", "error", "-ss", "16.65", "-to", "27.50", "-i", MP3, "-c:a", "libmp3lame", "-b:a", "192k", CLIP_MP3], check=True)

with open(r"C:\Users\rockd\.gemini\antigravity\brain\77977de2-159c-4cf8-9a41-afd03e61475d\scratch\promoat_4clip_quotes.json", "r", encoding="utf-8") as f:
    qdata = json.load(f)

def req(path, method="GET", data_obj=None, ctype="application/json", extra_headers=None):
    headers = {"Authorization": "Bearer " + KEY}
    if extra_headers:
        headers.update(extra_headers)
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

with open(CLIP_MP3, "rb") as f:
    ab = f.read()
su, up = req("/uploads", "POST", ab, "audio/mpeg")
if su != 201:
    raise SystemExit(f"Upload failed: {su} {up}")

body = {
    "mode": "talking_head",
    "character_id": qdata["character_id"],
    "audio_url": up["file_url"],
    "first_frame_url": qdata["frame_url"],
    "scene_prompt": "Pure exact framing and elements of the opening frame only: black vertical wood slats, black pegboard with glowing red-white RD logo and red code tag, black chair with red trim, black desk and laptop, presenter waist-up in blue denim jacket; completely static tripod camera, zero zoom, zero angle change, subtle natural hand gestures, clean Arabic lip-sync.",
    "resolution": "1080P",
    "language": "arabic",
    "use_dynamic_captions": False
}

se, est = req("/videos/estimate", "POST", body)
print("ESTIMATE:", se, json.dumps({k: est.get(k) for k in ["credits_required", "credits_balance", "billed_seconds", "warnings"]}, ensure_ascii=False), flush=True)
req_credits = est.get("credits_required")
if se != 200 or not est.get("sufficient_credits") or req_credits > 47:
    raise SystemExit(f"Aborting quote check: {est}")

body["expected_credits"] = req_credits
idem_key = str(uuid.uuid4())
sc, res = req("/videos", "POST", body, extra_headers={"Idempotency-Key": idem_key})
print("POST /videos:", sc, json.dumps(res, ensure_ascii=False), flush=True)
if sc not in (200, 201, 202):
    raise SystemExit("Submit failed")

wf_id = res["workflow_id"]
with open(STATE_FILE, "w", encoding="utf-8") as f:
    json.dump({"workflow_id": wf_id, "idempotency_key": idem_key, "submit": res}, f, ensure_ascii=False, indent=2)

last_sig = None
t0 = time.time()
while time.time() - t0 < 1200:
    time.sleep(10)
    sp, st = req(f"/jobs/{wf_id}/status")
    sig = (st.get("status"), st.get("phase"), st.get("progress"))
    if sig != last_sig:
        print(f"[{int(time.time()-t0)}s]", sp, json.dumps({k: st.get(k) for k in ["status", "phase", "progress", "error_code", "error_message"]}, ensure_ascii=False), flush=True)
        last_sig = sig
    if st.get("status") in ("completed", "failed"):
        with open(STATE_FILE, "w", encoding="utf-8") as f:
            json.dump({"workflow_id": wf_id, "idempotency_key": idem_key, "final": st}, f, ensure_ascii=False, indent=2)
        if st.get("status") == "completed" and st.get("video_url"):
            out_mp4 = r"c:\Users\rockd\Downloads\promote\rockdash_clipB_test.mp4"
            subprocess.run(["curl.exe", "-L", "-f", "-s", "-S", "-o", out_mp4, st["video_url"]], check=True)
            print("DOWNLOADED:", out_mp4, "bytes=", os.path.getsize(out_mp4), "credits_consumed=", st.get("credits_consumed"), flush=True)
        break
