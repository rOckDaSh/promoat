import subprocess, wave, struct, math, pathlib

scratch = pathlib.Path(r"C:\Users\rockd\.gemini\antigravity\brain\77977de2-159c-4cf8-9a41-afd03e61475d\scratch")
orig_mp3 = pathlib.Path(r"C:\Users\rockd\.gemini\antigravity\brain\77977de2-159c-4cf8-9a41-afd03e61475d\.user_uploaded\uploaded_media_1797104952799.mp3")
fix_mp3 = scratch / "fix_yefhamak.mp3"

orig_wav = scratch / "_orig_48k.wav"
fix_wav = scratch / "_fix_48k.wav"

subprocess.run(["ffmpeg", "-y", "-i", str(orig_mp3), "-ar", "48000", "-ac", "1", str(orig_wav)], check=True, capture_output=True)
subprocess.run(["ffmpeg", "-y", "-i", str(fix_mp3), "-ar", "48000", "-ac", "1", str(fix_wav)], check=True, capture_output=True)

def read_wav(p):
    with wave.open(str(p), "rb") as w:
        sr = w.getframerate()
        n = w.getnframes()
        raw = w.readframes(n)
        samples = list(struct.unpack(f"<{n}h", raw))
    return sr, samples

sr, s_orig = read_wav(orig_wav)
_, s_fix = read_wav(fix_wav)

def find_quietest(samples, sr, t_center, win_ms=80, step_ms=5):
    best_t, best_rms = t_center, 1e9
    half = int(win_ms * sr / 1000)
    win = int(15 * sr / 1000)
    c = int(t_center * sr)
    for idx in range(max(win, c - half), min(len(samples) - win, c + half), int(step_ms * sr / 1000)):
        seg = samples[idx - win//2 : idx + win//2]
        rms = math.sqrt(sum(x*x for x in seg) / len(seg))
        if rms < best_rms:
            best_rms = rms
            best_t = idx / sr
    return best_t, best_rms

t_in, r_in = find_quietest(s_orig, sr, 20.24, 90)
t_out, r_out = find_quietest(s_orig, sr, 20.76, 90)
f_in, fr_in = find_quietest(s_fix, sr, 2.36, 90)
f_out, fr_out = find_quietest(s_fix, sr, 2.94, 90)

print(f"Orig slot: {t_in:.3f} -> {t_out:.3f} (dur={t_out - t_in:.3f}s, rms={r_in:.1f}/{r_out:.1f})")
print(f"Fix  word: {f_in:.3f} -> {f_out:.3f} (dur={f_out - f_in:.3f}s, rms={fr_in:.1f}/{fr_out:.1f})")

# Measure speech RMS around 18.3..21.6 vs 0.2..3.9 to level match replacement cleanly
def rms_range(samples, sr, t0, t1):
    seg = samples[int(t0*sr):int(t1*sr)]
    return math.sqrt(sum(x*x for x in seg) / max(1, len(seg)))

orig_rms = rms_range(s_orig, sr, 18.3, 21.6)
fix_rms = rms_range(s_fix, sr, 0.2, 3.9)
gain = orig_rms / max(1.0, fix_rms)
print(f"RMS match: orig={orig_rms:.1f}, fix={fix_rms:.1f}, gain={gain:.3f}")

# Extract new word chunk and stretch slightly to exact slot + 2*crossfade(0.018s)
xf = 0.018
slot_dur = (t_out - t_in) + 2 * xf
fix_dur = f_out - f_in
tempo = fix_dur / (t_out - t_in)
tempo = max(0.85, min(1.25, tempo))
print(f"Applying atempo={tempo:.3f}, target_slot_dur={slot_dur:.3f}s")

pre_wav = scratch / "_pre.wav"
mid_wav = scratch / "_mid.wav"
post_wav = scratch / "_post.wav"
out_mp3 = pathlib.Path(r"c:\Users\rockd\Downloads\promote\voice_fixed_yefhamak.mp3")
check_mp3 = scratch / "new_yefhamak_check.mp3"

subprocess.run(["ffmpeg", "-y", "-i", str(orig_wav), "-t", f"{t_in + xf:.4f}", str(pre_wav)], check=True, capture_output=True)
subprocess.run(["ffmpeg", "-y", "-ss", f"{max(0, f_in - xf/2):.4f}", "-t", f"{(f_out - f_in) + xf:.4f}", "-i", str(fix_wav),
                "-af", f"volume={gain:.3f},atempo={tempo:.4f},highpass=f=85,equalizer=f=3200:t=q:w=1.5:g=1.5", str(mid_wav)], check=True, capture_output=True)
subprocess.run(["ffmpeg", "-y", "-ss", f"{t_out - xf:.4f}", "-i", str(orig_wav), str(post_wav)], check=True, capture_output=True)

tmp_joined = scratch / "_joined_12.wav"
subprocess.run(["ffmpeg", "-y", "-i", str(pre_wav), "-i", str(mid_wav),
                "-filter_complex", f"acrossfade=d={xf}:c1=tri:c2=tri", str(tmp_joined)], check=True, capture_output=True)
subprocess.run(["ffmpeg", "-y", "-i", str(tmp_joined), "-i", str(post_wav),
                "-filter_complex", f"acrossfade=d={xf}:c1=tri:c2=tri",
                "-c:a", "libmp3lame", "-ar", "48000", "-b:a", "192k", str(out_mp3)], check=True, capture_output=True)
subprocess.run(["ffmpeg", "-y", "-ss", "18.0", "-t", "4.0", "-i", str(out_mp3),
                "-c:a", "libmp3lame", "-b:a", "192k", str(check_mp3)], check=True, capture_output=True)

for p in [orig_wav, fix_wav, pre_wav, mid_wav, post_wav, tmp_joined]:
    p.unlink(missing_ok=True)
print("DONE:", out_mp3)
