import os
import json
import urllib.request

KEY = os.environ["PROMOAT_API_KEY"]
BASE = "https://platform.promoat.ai/api/partner/v1"

def get(path):
    req = urllib.request.Request(BASE + path, headers={"Authorization": "Bearer " + KEY})
    with urllib.request.urlopen(req, timeout=30) as resp:
        return json.loads(resp.read().decode("utf-8"))

summ = get("/usage/summary")
jobs = get("/usage/jobs?limit=50")
print("SUMMARY:", json.dumps(summ, ensure_ascii=False))
rows = jobs.get("jobs", jobs if isinstance(jobs, list) else [])
print(f"JOBS COUNT: {len(rows)}")
total_actual = 0
for j in rows:
    wf = j.get("workflow_id")
    jt = j.get("job_type")
    st = j.get("status")
    ca = j.get("credits_actual")
    total_actual += (ca or 0)
    md = j.get("metadata") or {}
    dur = md.get("duration_sec")
    res = md.get("resolution")
    vm = md.get("voice_mode")
    sc = md.get("scene_count")
    q = md.get("credits_quoted")
    at = j.get("queued_at")
    err = j.get("error") or md.get("error_message")
    print(f"- {at} | {wf} | {jt} | status={st} | quoted={q} | actual={ca} | dur={dur} | res={res} | voice_mode={vm} | scenes={sc} | err={err}")
print("TOTAL ACTUAL FROM ROWS:", total_actual)
