import os
import json, time, uuid, urllib.request, urllib.error, subprocess, os

KEY = os.environ["PROMOAT_API_KEY"]
BASE = "https://platform.promoat.ai/api/partner/v1"
SRC_WF = "partner_h3t_77e12d91cc253cfa264bce308ce0bb64"
STATE_FILE = r"C:\Users\rockd\.gemini\antigravity\brain\77977de2-159c-4cf8-9a41-afd03e61475d\scratch\promoat_edit_clip2_state.json"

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

body = {
    "lines": [
        {
            "scene_index": 0,
            "line": "تاني حاجة، Relevant، بيعبّر عن تخصصك عَشان العميل يِفْهَمَكْ وِيِلَائِيكْ بسرعة."
        }
    ],
    "expected_credits": 18
}
idem_key = str(uuid.uuid4())
sc, res = req(f"/videos/{SRC_WF}/edit-script", "POST", body, {"Idempotency-Key": idem_key})
print("POST edit-script:", sc, json.dumps(res, ensure_ascii=False), flush=True)
if sc not in (200, 201, 202):
    raise SystemExit("Edit submit failed")

wf_id = res["workflow_id"]
with open(STATE_FILE, "w", encoding="utf-8") as f:
    json.dump({"workflow_id": wf_id, "idempotency_key": idem_key, "submit": res}, f, ensure_ascii=False, indent=2)

last_sig = None
t0 = time.time()
while time.time() - t0 < 900:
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
            out_mp4 = r"c:\Users\rockd\Downloads\promote\rockdash_clip2_yela2eek.mp4"
            subprocess.run(["curl.exe", "-L", "-f", "-s", "-S", "-o", out_mp4, st["video_url"]], check=True)
            _, summ = req("/usage/summary")
            print("DOWNLOADED:", out_mp4, "bytes=", os.path.getsize(out_mp4), "credits_consumed=", st.get("credits_consumed"), "balance=", summ.get("credits_balance"), flush=True)
        break
