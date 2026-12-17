import json
import os
import subprocess
import time
import urllib.error
import urllib.request
import uuid
from pathlib import Path

SCRATCH = Path(r"C:\Users\rockd\.gemini\antigravity\brain\77977de2-159c-4cf8-9a41-afd03e61475d\scratch")
QUOTE_STATE = SCRATCH / "cta_adobe_quote_state.json"
JOB_STATE = SCRATCH / "cta_video_job_state.json"
OUT_MP4 = Path(r"c:\Users\rockd\Downloads\promote\cta_video_promoat_raw.mp4")

BASE = "https://platform.promoat.ai/api/partner/v1"
KEY = os.environ["PROMOAT_API_KEY"].strip()

st = json.loads(QUOTE_STATE.read_text(encoding="utf-8"))
body = dict(st["video_body"])
body["expected_credits"] = int(st["estimate_with_v2_prompt"]["credits_required"])

idem_key = str(uuid.uuid4())

def req_json(method, path, payload=None, extra_headers=None):
    headers = {"Authorization": "Bearer " + KEY}
    data = None
    if payload is not None:
        headers["Content-Type"] = "application/json; charset=utf-8"
        data = json.dumps(payload, ensure_ascii=False).encode("utf-8")
    if extra_headers:
        headers.update(extra_headers)
    req = urllib.request.Request(BASE + path, data=data, headers=headers, method=method)
    with urllib.request.urlopen(req, timeout=60) as r:
        return json.loads(r.read().decode("utf-8"))

# Queue job with 503 retry on same key
q_res = None
for attempt in range(3):
    try:
        q_res = req_json("POST", "/videos", body, {"Idempotency-Key": idem_key})
        break
    except urllib.error.HTTPError as e:
        txt = e.read().decode("utf-8", errors="replace")
        print(f"Queue HTTPError {e.code}: {txt}", flush=True)
        if e.code == 503 and attempt < 2:
            time.sleep(5)
            continue
        raise

wf = q_res["workflow_id"]
print("QUEUED:", json.dumps(q_res, ensure_ascii=False), flush=True)
JOB_STATE.write_text(json.dumps({"workflow_id": wf, "idempotency_key": idem_key, "queue": q_res}, indent=2), encoding="utf-8")

# Poll until terminal status
elapsed = 0
final = None
while True:
    try:
        r = req_json("GET", f"/jobs/{wf}/status")
        print(json.dumps({"t": elapsed, "status": r.get("status"), "phase": r.get("phase"), "progress": r.get("progress")}), flush=True)
        if r.get("status") in ("completed", "failed"):
            final = r
            break
    except Exception as e:
        print("Poll error:", e, flush=True)
    step = 30 if elapsed >= 600 else 10
    time.sleep(step)
    elapsed += step
    if elapsed >= 2700:
        print("POLL_TIMEOUT", flush=True)
        break

summary = req_json("GET", "/usage/summary")
jobs = req_json("GET", "/usage/jobs?limit=5")
job_row = next((j for j in jobs.get("jobs", []) if j.get("workflow_id") == wf), None)
scenes = None
if final and final.get("status") == "completed":
    try:
        scenes = req_json("GET", f"/videos/{wf}/scenes")
    except Exception as e:
        print("Scenes fetch error:", e, flush=True)
    if final.get("video_url"):
        subprocess.run(["curl.exe", "-L", "-f", "-s", "-S", "-o", str(OUT_MP4), final["video_url"]], check=True)

JOB_STATE.write_text(json.dumps({
    "workflow_id": wf,
    "idempotency_key": idem_key,
    "queue": q_res,
    "final": final,
    "job_row": job_row,
    "scenes": scenes,
    "credits_balance_after": summary.get("credits_balance"),
}, ensure_ascii=False, indent=2), encoding="utf-8")

print("FINAL_STATUS:", final.get("status") if final else None, "CREDITS_CONSUMED:", final.get("credits_consumed") if final else None, "BAL:", summary.get("credits_balance"), flush=True)
