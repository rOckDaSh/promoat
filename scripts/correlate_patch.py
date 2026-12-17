import numpy as np, subprocess, wave
from pathlib import Path

scr = Path(r"C:\Users\rockd\.gemini\antigravity\brain\77977de2-159c-4cf8-9a41-afd03e61475d\scratch")
w_p = scr / "_patch_vid.wav"
subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", r"c:\Users\rockd\Downloads\promote\cta_patch_8s_promoat_raw.mp4", "-vn", "-ar", "16000", "-ac", "1", str(w_p)], check=True)

def load(p):
    with wave.open(str(p), "rb") as w:
        return np.frombuffer(w.readframes(w.getnframes()), dtype=np.int16).astype(np.float32)

def env(x, hop=160):
    n = len(x)//hop
    return np.sqrt(np.mean(x[:n*hop].reshape(n, hop)**2, axis=1))

ep = env(load(w_p))
ea = env(load(scr / "_v2_aud.wav"))

seg = ea[5155:5910]
sn = (seg - np.mean(seg))/(np.std(seg)+1e-6)
best_c, best_j = -1e9, 0
for j in range(0, len(ep)-len(seg)+1):
    c_seg = ep[j:j+len(seg)]
    c = float(np.dot(sn, (c_seg - np.mean(c_seg))/(np.std(c_seg)+1e-6))/len(seg))
    if c > best_c: best_c, best_j = c, j

print(f"PATCH BEST START FOR V2_AUD[51.55:59.10] -> PATCH_VID[{best_j*0.01:.2f} : {best_j*0.01 + 7.55:.2f}] | corr={best_c:.3f}")
for off in range(0, 700, 100):
    s = ea[5155+off : 5155+off+100]
    sn2 = (s - np.mean(s))/(np.std(s)+1e-6)
    bc, bj = -1e9, 0
    for j in range(0, len(ep)-100+1):
        c2 = ep[j:j+100]
        c = float(np.dot(sn2, (c2-np.mean(c2))/(np.std(c2)+1e-6))/100)
        if c > bc: bc, bj = c, j
    print(f"  V2_AUD {(5155+off)*0.01:5.2f}s -> PATCH_VID {bj*0.01:5.2f}s (expected {(bj - off)*0.01:+.2f}s) | corr={bc:.3f}")

ec = env(load(scr / "_cta_vid.wav"))
s5 = ea[5933:6284]
sn5 = (s5 - np.mean(s5))/(np.std(s5)+1e-6)
bc5, bj5 = -1e9, 0
for j in range(1600, 1850):
    c5 = ec[j:j+len(s5)]
    r5 = float(np.dot(sn5, (c5-np.mean(c5))/(np.std(c5)+1e-6))/len(s5))
    if r5 > bc5: bc5, bj5 = r5, j
print(f"C5 V2_AUD[59.33:62.84] -> CTA_VID[{bj5*0.01:.2f} : {bj5*0.01+3.51:.2f}] | corr={bc5:.3f}")
