import numpy as np, subprocess, wave
from pathlib import Path

scr = Path(r"C:\Users\rockd\.gemini\antigravity\brain\77977de2-159c-4cf8-9a41-afd03e61475d\scratch")
w_p = scr / "_p5_vid.wav"
subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", r"c:\Users\rockd\Downloads\promote\cta_patch_dollar_5s_promoat_raw.mp4", "-vn", "-ar", "16000", "-ac", "1", str(w_p)], check=True)

def load(p):
    with wave.open(str(p), "rb") as w:
        return np.frombuffer(w.readframes(w.getnframes()), dtype=np.int16).astype(np.float32)

def env(x, hop=160):
    n = len(x)//hop
    return np.sqrt(np.mean(x[:n*hop].reshape(n, hop)**2, axis=1))

ep = env(load(w_p))
ea = env(load(scr / "_v2_aud.wav"))

seg = ea[7230:7707]
sn = (seg - np.mean(seg))/(np.std(seg)+1e-6)
best_c, best_j = -1e9, 0
for j in range(0, len(ep)-len(seg)+1):
    c_seg = ep[j:j+len(seg)]
    c = float(np.dot(sn, (c_seg - np.mean(c_seg))/(np.std(c_seg)+1e-6))/len(seg))
    if c > best_c: best_c, best_j = c, j

print(f"P5 BEST START FOR V2_AUD[72.30:77.07] -> P5_VID[{best_j*0.01:.2f} : {best_j*0.01 + 4.77:.2f}] | corr={best_c:.3f}")
for off in range(0, 420, 100):
    s = ea[7230+off : 7230+off+80]
    sn2 = (s - np.mean(s))/(np.std(s)+1e-6)
    bc, bj = -1e9, 0
    for j in range(0, len(ep)-80+1):
        c2 = ep[j:j+80]
        c = float(np.dot(sn2, (c2-np.mean(c2))/(np.std(c2)+1e-6))/80)
        if c > bc: bc, bj = c, j
    print(f"  V2_AUD {(7230+off)*0.01:5.2f}s -> P5_VID {bj*0.01:5.2f}s (expected {(bj - off)*0.01:+.2f}s) | corr={bc:.3f}")
