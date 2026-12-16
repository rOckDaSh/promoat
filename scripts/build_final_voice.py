import subprocess, numpy as np, wave

UP_MP3 = r"C:\Users\rockd\.gemini\antigravity\brain\77977de2-159c-4cf8-9a41-afd03e61475d\.user_uploaded\uploaded_media_1797172080841.mp3"
C2_MP4 = r"c:\Users\rockd\Downloads\promote\rockdash_clip2_yela2eek.mp4"
UP_FULL = r"C:\Users\rockd\.gemini\antigravity\brain\77977de2-159c-4cf8-9a41-afd03e61475d\scratch\up_full_48k.wav"
C2_SEG = r"C:\Users\rockd\.gemini\antigravity\brain\77977de2-159c-4cf8-9a41-afd03e61475d\scratch\c2_seg0.wav"
W_RAW = r"C:\Users\rockd\.gemini\antigravity\brain\77977de2-159c-4cf8-9a41-afd03e61475d\scratch\w_raw_v2.wav"
W_EQ = r"C:\Users\rockd\.gemini\antigravity\brain\77977de2-159c-4cf8-9a41-afd03e61475d\scratch\w_eq_v2.wav"
OUT_WAV = r"C:\Users\rockd\.gemini\antigravity\brain\77977de2-159c-4cf8-9a41-afd03e61475d\scratch\voice_final_yela2eek.wav"
OUT_MP3 = r"c:\Users\rockd\Downloads\promote\voice_final_yela2eek.mp3"
CHK_CLIP = r"C:\Users\rockd\.gemini\antigravity\brain\77977de2-159c-4cf8-9a41-afd03e61475d\scratch\chk_final_phrase.wav"

sr = 48000
subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", UP_MP3, "-ar", "48000", "-ac", "1", UP_FULL], check=True)
# Word "ويلائيك" inside c2_seg0: 5.36 -> 5.93 (full trailing 'k' preserved!)
subprocess.run(["ffmpeg", "-y", "-v", "error", "-ss", "5.36", "-to", "5.93", "-i", C2_SEG, W_RAW], check=True)
# Warm EQ match to Adobe Podcast + crisp cadence (1.12 keeps vowel + trailing 'k' natural before بسرعة)
subprocess.run([
    "ffmpeg", "-y", "-v", "error", "-i", W_RAW,
    "-af", "equalizer=f=150:t=q:w=1.1:g=4.5,equalizer=f=3400:t=q:w=1.5:g=-3.0,lowpass=f=7000,atempo=1.12",
    W_EQ
], check=True)

with wave.open(UP_FULL, "rb") as w:
    up_x = np.frombuffer(w.readframes(w.getnframes()), dtype=np.int16).astype(np.float64) / 32768.0
with wave.open(W_EQ, "rb") as w:
    wx = np.frombuffer(w.readframes(w.getnframes()), dtype=np.int16).astype(np.float64) / 32768.0

# Match RMS to surrounding phrase ("عشان العميل يفهمك")
ref_rms = np.sqrt(np.mean(up_x[int(20.94*sr):int(21.42*sr)]**2))
wx = wx * (ref_rms / max(np.sqrt(np.mean(wx**2)), 1e-6))

# Clean crossfade splice (pre up to 20.95s, post from 21.43s right at 'بسرعة' onset)
xf = int(0.010 * sr)  # 10ms overlap crossfade
pre = up_x[:int(20.95*sr)].copy()
post = up_x[int(21.43*sr):].copy()

# Crossfade pre tail with wx head
w1 = wx.copy()
t_out = np.linspace(1.0, 0.0, xf)
t_in = np.linspace(0.0, 1.0, xf)
pre[-xf:] = pre[-xf:] * t_out + w1[:xf] * t_in
mid = w1[xf:-xf]
# Crossfade wx tail with post head
post_head = w1[-xf:] * t_out + post[:xf] * t_in
out = np.concatenate([pre, mid, post_head, post[xf:]])

out_i16 = np.clip(out * 32767.0, -32768, 32767).astype(np.int16)
with wave.open(OUT_WAV, "wb") as w:
    w.setnchannels(1); w.setsampwidth(2); w.setframerate(sr)
    w.writeframes(out_i16.tobytes())

# Encode cleanly to 192kbps 48kHz MP3 matching original uploaded MP3 format
subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", OUT_WAV, "-ar", "48000", "-ac", "1", "-c:a", "libmp3lame", "-b:a", "192k", OUT_MP3], check=True)
# Extract 19.6 -> 22.8 check snippet
subprocess.run(["ffmpeg", "-y", "-v", "error", "-ss", "19.6", "-to", "22.8", "-i", OUT_MP3, CHK_CLIP], check=True)
print("BUILT:", OUT_MP3, "orig_dur=", len(up_x)/sr, "new_dur=", len(out)/sr)
