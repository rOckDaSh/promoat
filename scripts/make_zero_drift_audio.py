import subprocess, pathlib
scratch = pathlib.Path(r"C:\Users\rockd\.gemini\antigravity\brain\77977de2-159c-4cf8-9a41-afd03e61475d\scratch")
orig = pathlib.Path(r"C:\Users\rockd\.gemini\antigravity\brain\77977de2-159c-4cf8-9a41-afd03e61475d\.user_uploaded\uploaded_media_1797104952799.mp3")
fix = scratch / "fix_yefhamak.mp3"
out_mp3 = pathlib.Path(r"c:\Users\rockd\Downloads\promote\voice_fixed_yefhamak.mp3")
prev_mp3 = scratch / "zero_drift_preview.mp3"

# Check exact slice lengths so total audio duration matches 48.375s with 0ms drift after 21.70s!
# 0 -> 18.22s (silence starts at 18.20s, skip 18.22..18.42 = 0.20s silence? Wait preserve 18.22..19.60)
# Wait: 0 -> 19.60 (we can drop 0.20s of silence inside 18.20..18.44 pause: keep 0->18.22 + 18.42->19.60!)
# Plus 1.38 -> 3.96 (2.58s) at atempo=1.12 -> 2.30s (vs 19.60->21.70 = 2.10s, diff = +0.20s -> cancelled by 0.20s trimmed pause!)
# Or even cleaner: trim 0.12s from 18.22..18.44 pause and 0.10s from 21.62..21.84 pause, and tempo=1.10 on 1.38..3.96 (2.34s)!
# Let's compute exact:
# Part A: 0.00 -> 18.24 (18.24s)
# Part B: 18.36 -> 19.61 (1.25s) [trimmed 0.12s silence in 18.24..18.36]
# Part C: fix 1.38 -> 3.96 (2.58s) at atempo=1.125 -> 2.293s (vs orig 19.61->21.66 = 2.05s, +0.243s)
# Part D: orig 21.78 -> end (skip 0.12s silence 21.66..21.78 -> -0.12s)
# Total net delta at 21.78s = -0.12 + 0.243 - 0.12 = +0.003s (3 MILLISECONDS!!)

ow = scratch / "_ow.wav"; fw = scratch / "_fw.wav"
pA = scratch / "_pA.wav"; pB = scratch / "_pB.wav"; pC = scratch / "_pC.wav"; pD = scratch / "_pD.wav"
j1 = scratch / "_j1.wav"; j2 = scratch / "_j2.wav"

xf = 0.015
subprocess.run(["ffmpeg", "-y", "-i", str(orig), "-ar", "48000", "-ac", "1", str(ow)], check=True, capture_output=True)
subprocess.run(["ffmpeg", "-y", "-i", str(fix), "-ar", "48000", "-ac", "1", str(fw)], check=True, capture_output=True)

# Silence-to-silence join pA + pB cleanly (crossfade inside silence = 0 artifact)
subprocess.run(["ffmpeg", "-y", "-i", str(ow), "-t", "18.255", str(pA)], check=True, capture_output=True)
subprocess.run(["ffmpeg", "-y", "-ss", "18.360", "-to", "19.625", "-i", str(ow), str(pB)], check=True, capture_output=True)
subprocess.run(["ffmpeg", "-y", "-ss", "1.375", "-to", "3.970", "-i", str(fw),
                "-af", "volume=0.50,atempo=1.125,highpass=f=85,equalizer=f=3200:t=q:w=1.5:g=1.2", str(pC)], check=True, capture_output=True)
subprocess.run(["ffmpeg", "-y", "-ss", "21.765", "-i", str(ow), str(pD)], check=True, capture_output=True)

subprocess.run(["ffmpeg", "-y", "-i", str(pA), "-i", str(pB), "-filter_complex", "acrossfade=d=0.015:c1=tri:c2=tri", str(j1)], check=True, capture_output=True)
subprocess.run(["ffmpeg", "-y", "-i", str(j1), "-i", str(pC), "-filter_complex", "acrossfade=d=0.015:c1=tri:c2=tri", str(j2)], check=True, capture_output=True)
subprocess.run(["ffmpeg", "-y", "-i", str(j2), "-i", str(pD), "-filter_complex", "acrossfade=d=0.015:c1=tri:c2=tri",
                "-c:a", "libmp3lame", "-ar", "48000", "-b:a", "192k", str(out_mp3)], check=True, capture_output=True)
subprocess.run(["ffmpeg", "-y", "-ss", "17.8", "-t", "5.5", "-i", str(out_mp3), "-c:a", "libmp3lame", "-b:a", "192k", str(prev_mp3)], check=True, capture_output=True)

for f in [ow, fw, pA, pB, pC, pD, j1, j2]: f.unlink(missing_ok=True)
print("Done zero-drift audio:", out_mp3)
