import os
import json, urllib.request, urllib.error

KEY = os.environ["PROMOAT_API_KEY"]
BASE = "https://platform.promoat.ai/api/partner/v1"

def req(path, method="GET", obj=None):
    headers = {"Authorization": "Bearer " + KEY}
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

_, summ = req("/usage/summary")
_, voices = req("/voices")
vlist = voices.get("voices", [])
vid = vlist[0]["voice_id"] if vlist else "sv_placeholder"
print("BALANCE:", summ.get("credits_balance"), "| VOICES:", [(v.get("voice_id"), v.get("name"), v.get("kind")) for v in vlist[:3]])

with open(r"C:\Users\rockd\.gemini\antigravity\brain\77977de2-159c-4cf8-9a41-afd03e61475d\scratch\promoat_4clip_quotes.json", "r", encoding="utf-8") as f:
    qdata = json.load(f)

scripts = [
    ("Clip1_Hook_Rule1", "اِسْمِ البْرَانْدِ الغَلَطْ مُمْكِنْ يِكَلِّفَكْ سِنِينْ تَصْحِيحْ وَفْلُوسْ تَسْوِيقْ عَ الفَاضِي. دُولْ خَمَسْ حَاجَاتْ تِتْأَكِّدْ مِنْهُمْ قَبْلِ مَا تِخْتَارْ اِسْمِ مَشْرُوعَكْ. أَوِّلْ حَاجَةْ يِكُونْ Memorable وِلُهْ قِصَّةْ، يِعَلَّقْ مِنْ أَوِّلْ مَرَّةْ زَيِّ تْرِيكْسِسْ، جَمَعْنَا Trick مَعْ ces مِنْ آخِرْ Success."),
    ("Clip2_Rule2_Rule3", "تَانِي حَاجَةْ يِكُونْ Relevant، بِيِعَبَّرْ عَنْ تَخَصُّصَكْ عَشَانْ العَمِيلْ يِفْهَمَكْ وِيِلْقَاكْ بِسُرْعَةْ. تَالِتْ حَاجَةْ أُوصَيِّرْ وَسَهْلْ النُّطْقِ وَالكِتَابَةْ، خَفِيفْ عَ اللِّسَانْ زَيِّ Nike و Uber و Zain و أَيِّ حَدّْ يِكْتِبُه صَحّْ."),
    ("Clip3_Rule4", "رَابِعْ حَاجَةْ وَالأَهَمّْ يِكُونْ Protective، دَوَّرْ فِي مَكْتَبِ العَلَامَاتِ التِّجَارِيَّةْ فِي مَصْرْ أَوْ WIPO دَوْلِيّاً الأَوِّلْ، لِأَنِّ الدُّومِينْ بِيِتْعَوَّضْ لَكِنِ الاِسْمِ المِسَجَّلْ لَأْ."),
    ("Clip4_Rule5_CTA", "خَامِسْ حَاجَةْ الدُّومِينْ وَالسُّوشْيَالْ، الأَفْضَلْ تِبْدَأْ بـ dot com أَوْ dot ai و dot io لِلـ Tech وَالـ SaaS. افْحَصُه فِي ثَانْيَةْ عَلَى مَوْقِعْنَا، وَلَوْ عَايِزْ كُتَيِّبْ مَجَّانِي بِأَرْبَعْ شُرُوطْ زِيَادَةْ اِكْتِبْ بْرَانْد فِي الكُومِنْتَاتْ.")
]

total = 0
for name, txt in scripts:
    body = {
        "mode": "talking_head",
        "character_id": qdata["character_id"],
        "voice_id": vid,
        "script": txt,
        "first_frame_url": qdata["frame_url"],
        "resolution": "1080P",
        "language": "arabic",
        "use_dynamic_captions": False
    }
    se, est = req("/videos/estimate", "POST", body)
    c = est.get("credits_required", 0)
    total += c
    print(name, "status=", se, "credits=", c, "est_s=", est.get("estimated_seconds"), "sufficient=", est.get("sufficient_credits"))

print("TOTAL 4-CLIP SCRIPT ESTIMATE:", total, "| BALANCE:", summ.get("credits_balance"))
