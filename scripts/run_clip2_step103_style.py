import os
import json, time, uuid, urllib.request, urllib.error, subprocess, os

KEY = os.environ["PROMOAT_API_KEY"]
BASE = "https://platform.promoat.ai/api/partner/v1"
STATE_FILE = r"C:\Users\rockd\.gemini\antigravity\brain\77977de2-159c-4cf8-9a41-afd03e61475d\scratch\promoat_clip2_v2_state.json"

with open(r"C:\Users\rockd\.gemini\antigravity\brain\77977de2-159c-4cf8-9a41-afd03e61475d\scratch\promoat_4clip_quotes.json", "r", encoding="utf-8") as f:
    qdata = json.load(f)

script_clip2 = (
    "تاني حاجة، Relevant، بيعبّر عن تخصصك عَشان العميل يِفْهَمَكْ ويلقاك بسرعة. "
    "تالِت حاجة، أُوصَيَّر وسهل، زَيّ Nike و Uber و Zain، أي حد يكتبه صح."
)

video_idea = (
    "Tight medium close-up shot (chest-up and hands above the black studio desk with MacBook Pro in bottom-right foreground only) "
    "of the same male presenter seated behind his black studio desk. Keep the exact same locked static tripod chest-up framing "
    "throughout the entire video: MacBook Pro laptop in bottom-right foreground, dark vertical wood-slat wall and black pegboard "
    "with glowing red-and-white RD logo and red </> symbol behind him, blue denim jacket over grey ribbed sweater with small lapel mic, "
    "black gaming chair with red trim. Natural hand gestures above the desk: NEVER zoom in tightly on face, NEVER add a boom or desk mic, "
    "NEVER zoom out, NEVER wide shot, NEVER show below the desk."
)

scene_prompt = (
    "Locked static medium close-up camera on tripod above the black desk surface, chest-up and hands on desk only. "
    "Keep the exact upper-left RD pegboard logo and wood-slat wall identical to the opening frame. Strictly no tight face zoom, "
    "no extra microphone, no wide-angle cuts, nothing visible below the dark tabletop."
)

body = {
    "mode": "talking_head",
    "character_id": qdata["character_id"],
    "voice_id": "pv_20261210T213416Z-ogljq0ru0lhknjuj",
    "script": script_clip2,
    "first_frame_url": qdata["frame_url"],
    "video_idea": video_idea,
    "scene_prompt": scene_prompt,
    "resolution": "1080P",
    "language": "arabic",
    "use_dynamic_captions": False
}

def req(path, method="GET", obj=None, extra_headers=None):
    headers = {"Authorization": "Bearer " + KEY}
    if extra_headers:
        headers.update(extra_headers)
    data = None
    if obj is not None:
        headers["Content-Type"] = "application/json"
        data = json.dumps(obj).encode("utf-8")
    r = urllib.request.Request(BASE + path, data=data, headers=headers, method=method)
    try:
        with urllib.request.urlopen(r, timeout=60) as resp:
            return resp.status, json.loads(resp.read().decode("utf-8"))
    except urllib.error.HTTPError as e:
        return e.code, json.loads(e.read().decode("utf-8"))

se, est = req("/videos/estimate", "POST", body)
print("ESTIMATE:", se, json.dumps({k: est.get(k) for k in ["credits_required", "credits_balance", "estimated_seconds", "billed_seconds", "sufficient_credits", "warnings"]}, ensure_ascii=False), flush=True)
req_c = est.get("credits_required")
if se != 200 or not est.get("sufficient_credits") or req_c > 75:
    raise SystemExit(f"Aborting quote check: {est}")

body["expected_credits"] = req_c
idem_key = str(uuid.uuid4())
sc, res = req("/videos", "POST", body, {"Idempotency-Key": idem_key})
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
            out_mp4 = r"c:\Users\rockd\Downloads\promote\rockdash_clip2_script_test.mp4"
            subprocess.run(["curl.exe", "-L", "-f", "-s", "-S", "-o", out_mp4, st["video_url"]], check=True)
            print("DOWNLOADED:", out_mp4, "bytes=", os.path.getsize(out_mp4), "credits_consumed=", st.get("credits_consumed"), flush=True)
        break
