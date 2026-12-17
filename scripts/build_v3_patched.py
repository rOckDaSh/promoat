import subprocess
from pathlib import Path

SCRATCH   = Path(r"C:\Users\rockd\.gemini\antigravity\brain\77977de2-159c-4cf8-9a41-afd03e61475d\scratch")
P1_VID    = Path(r"c:\Users\rockd\Downloads\promote\brand_video_raw_fixed_voice.mp4")
V2_ORIG   = Path(r"c:\Users\rockd\Downloads\promote\brand_video_v2_1080p.mp4")
CTA_VID   = Path(r"c:\Users\rockd\Downloads\promote\cta_video_promoat_raw.mp4")
PATCH_VID = Path(r"c:\Users\rockd\Downloads\promote\cta_patch_8s_promoat_raw.mp4")
P5_VID    = Path(r"c:\Users\rockd\Downloads\promote\cta_patch_dollar_5s_promoat_raw.mp4")
AUD_V2    = Path(r"c:\Users\rockd\Downloads\promote\voice_master_adobe_clean_v2.mp3")
FULL_OUT  = Path(r"c:\Users\rockd\Downloads\promote\brand_video_full_cta_raw.mp4")

fc = (
    # Part 1: 0.000 -> 38.050 (38.050s) + 38.050 -> 44.240 (6.190s)
    "[0:v]trim=0.000:38.050,setpts=PTS-STARTPTS,fps=24,setsar=1[p0];"
    "[1:v]trim=41.350:47.540,setpts=PTS-STARTPTS,fps=24,setsar=1[p1];"
    # CTA C0: 44.240 -> 51.530 (7.290s)
    "[2:v]trim=0.020:7.310,setpts=PTS-STARTPTS,fps=24,setsar=1[c0];"
    # Clean 1-scene Promoat patch 1 ("فولو + كتاب مجاني"): 51.530 -> 59.330 (7.800s)
    "[3:v]trim=0.000:7.800,setpts=PTS-STARTPTS,fps=24,crop=590:1036:0:45,scale=720:1264:flags=lanczos,unsharp=3:3:0.3,setsar=1[cpatch];"
    # CTA C5 ("ولينك... خطوة بخطوة"): 59.330 -> 63.680 (4.350s)
    "[2:v]trim=16.800:21.150,setpts=PTS-STARTPTS,fps=24,setsar=1[c5];"
    # CTA C6 ("وتابعني... ببلاش خالص"): 63.680 -> 72.300 (8.620s)
    "[2:v]trim=22.080:30.640,setpts=(8.620/8.560)*(PTS-STARTPTS),fps=24,setsar=1[c6];"
    # Clean 1-scene Promoat patch 2 ("وتاني حاجة... بـ 3 دولار بس"): 72.300 -> 77.070 (4.770s 1:1)
    "[4:v]trim=0.020:4.790,setpts=PTS-STARTPTS,fps=24,setsar=1[cp5];"
    "[p0][p1][c0][cpatch][c5][c6][cp5]concat=n=7:v=1:a=0,format=yuv420p[fullv]"
)

subprocess.run([
    "ffmpeg", "-y", "-v", "error",
    "-i", str(P1_VID), "-i", str(V2_ORIG), "-i", str(CTA_VID), "-i", str(PATCH_VID), "-i", str(P5_VID), "-i", str(AUD_V2),
    "-filter_complex", fc, "-map", "[fullv]", "-map", "5:a",
    "-c:v", "libx264", "-crf", "15", "-preset", "medium", "-r", "24", "-pix_fmt", "yuv420p",
    "-c:a", "aac", "-b:a", "256k", "-ar", "48000", "-ac", "2", "-shortest", "-movflags", "+faststart",
    str(FULL_OUT)
], check=True)

dur = subprocess.check_output([
    "ffprobe", "-v", "error", "-show_entries", "format=duration",
    "-of", "default=noprint_wrappers=1:nokey=1", str(FULL_OUT)
]).decode().strip()

end_preview = SCRATCH / "_verify_end.mp4"
subprocess.run([
    "ffmpeg", "-y", "-v", "error", "-ss", "69.0", "-i", str(FULL_OUT),
    "-c:v", "libx264", "-crf", "20", "-preset", "veryfast", "-c:a", "aac", "-b:a", "192k",
    str(end_preview)
], check=True)

print(f"BUILT_V4 FULL_OUT={dur}s bytes={FULL_OUT.stat().st_size} | END_PREVIEW={end_preview.stat().st_size}")
