import numpy as np, wave
from pathlib import Path

scr = Path(r"C:\Users\rockd\.gemini\antigravity\brain\77977de2-159c-4cf8-9a41-afd03e61475d\scratch")
def load(p):
    with wave.open(str(p), "rb") as w:
        return np.frombuffer(w.readframes(w.getnframes()), dtype=np.int16).astype(np.float32)
def env(x, hop=160):
    n = len(x)//hop
    return np.sqrt(np.mean(x[:n*hop].reshape(n, hop)**2, axis=1))

ea = env(load(scr / "_v2_aud.wav"))
ec = env(load(scr / "_cta_vid.wav"))

print("=== 0.8s sub-window mapping across 59.0..63.2s ===")
for t in range(5900, 6280, 40):
    s = ea[t:t+80]
    if np.std(s) < 1e-3: continue
    sn = (s - np.mean(s))/(np.std(s)+1e-6)
    bc, bj = -1e9, 0
    for j in range(1650, 2120):
        c = ec[j:j+80]
        r = float(np.dot(sn, (c-np.mean(c))/(np.std(c)+1e-6))/80)
        if r > bc: bc, bj = r, j
    print(f"V2_AUD {t*0.01:5.2f}s -> CTA_VID {bj*0.01:5.2f}s | diff={(bj-t)*0.01:+6.2f}s | corr={bc:.3f}")

print("\n=== 50ms energy bars: V2_AUD[59.20..63.20] ===")
for t in range(5920, 6320, 5):
    r = float(np.mean(ea[t:t+5])) / 32768.0
    print(f"{t*0.01:5.2f}s {r:5.3f} {'#'*int(min(30, r*120))}")

print("\n=== 50ms energy bars: CTA_VID[16.80..21.40] ===")
for t in range(1680, 2140, 5):
    r = float(np.mean(ec[t:t+5])) / 32768.0
    print(f"{t*0.01:5.2f}s {r:5.3f} {'#'*int(min(30, r*120))}")
