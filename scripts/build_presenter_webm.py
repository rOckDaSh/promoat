import os, time, subprocess, pathlib
from concurrent.futures import ProcessPoolExecutor
import numpy as np
import onnxruntime as ort
from PIL import Image, ImageFilter

MODEL_PATH = os.path.expanduser(r"~\.u2net\u2net.onnx")
SRC_VID = pathlib.Path(r"c:\Users\rockd\Downloads\promote\brand_video_final_1080p.mp4")
OUT_WEBM = pathlib.Path(r"c:\Users\rockd\Downloads\promote\rockdash-live-reel\assets\presenter_cut.webm")
W, H = 720, 1264

_SESS = None
_IN_NAME = None

def _init_worker():
    global _SESS, _IN_NAME
    so = ort.SessionOptions()
    so.intra_op_num_threads = 4
    so.inter_op_num_threads = 1
    _SESS = ort.InferenceSession(MODEL_PATH, sess_options=so, providers=["CPUExecutionProvider"])
    _IN_NAME = _SESS.get_inputs()[0].name

def _infer_small_mask(rgb_bytes: bytes) -> np.ndarray:
    im = Image.frombytes("RGB", (W, H), rgb_bytes).resize((320, 320), Image.Resampling.LANCZOS)
    arr = np.asarray(im, dtype=np.float32)
    arr = arr / max(float(np.max(arr)), 1e-6)
    tmp = np.empty((1, 3, 320, 320), dtype=np.float32)
    tmp[0, 0] = (arr[:, :, 0] - 0.485) / 0.229
    tmp[0, 1] = (arr[:, :, 1] - 0.456) / 0.224
    tmp[0, 2] = (arr[:, :, 2] - 0.406) / 0.225
    pred = _SESS.run(None, {_IN_NAME: tmp})[0][0, 0]
    mi, ma = float(pred.min()), float(pred.max())
    pred = (pred - mi) / max(ma - mi, 1e-6)
    return (np.clip(pred, 0.0, 1.0) * 255.0).astype(np.uint8)

def clean_rgba_bytes(rgb_bytes: bytes, small_mask_u8: np.ndarray) -> bytes:
    mask_full = Image.fromarray(small_mask_u8, mode="L").resize((W, H), Image.Resampling.LANCZOS)
    mask_f32 = np.asarray(mask_full, dtype=np.float32)
    arr = np.frombuffer(rgb_bytes, dtype=np.uint8).reshape((H, W, 3)).astype(np.float32)
    r, g, b = arr[:, :, 0], arr[:, :, 1], arr[:, :, 2]

    a_hard = np.clip((mask_f32 - 132.0) * (255.0 / 112.0), 0.0, 255.0)
    a_img = Image.fromarray(a_hard.astype(np.uint8), mode="L")
    a_eroded = a_img.filter(ImageFilter.MinFilter(3))
    a_clean = np.asarray(a_eroded.filter(ImageFilter.GaussianBlur(0.85)), dtype=np.float32)

    a_deep = np.asarray(a_eroded.filter(ImageFilter.MinFilter(11)), dtype=np.float32)
    rim_band = (a_clean > 0) & (a_deep < 248)
    upper = np.zeros_like(rim_band)
    upper[:int(H * 0.60), :] = True

    lum = 0.299 * r + 0.587 * g + 0.114 * b
    skin_guard = ((r - b) > 22) & (r > 120)

    cool_rim = rim_band & upper & (~skin_guard) & ((b >= r - 8) | (lum > 68))
    strength = np.clip((255.0 - a_deep) / 255.0, 0.0, 1.0)
    target_r = np.minimum(r, 38.0) + 16.0 * strength
    target_g = np.minimum(g, 22.0)
    target_b = np.minimum(b, 22.0)

    blend = np.where(cool_rim, np.clip((lum - 38.0) / 70.0, 0.50, 0.98), 0.0)
    r = r * (1.0 - blend) + target_r * blend
    g = g * (1.0 - blend) + target_g * blend
    b = b * (1.0 - blend) + target_b * blend

    non_skin_rim = rim_band & (~skin_guard)
    max_rg = np.maximum(r, g)
    b = np.where(non_skin_rim, np.minimum(b, max_rg * 0.88), b)

    tight_edge = (a_clean > 0) & (a_clean < 225)
    ear_fringe = tight_edge & upper & (lum > 145)
    r = np.where(ear_fringe, r * 0.72 + 22.0, r)
    g = np.where(ear_fringe, g * 0.62 + 8.0, g)
    b = np.where(ear_fringe, b * 0.58 + 8.0, b)

    out = np.stack([np.clip(r, 0, 255), np.clip(g, 0, 255), np.clip(b, 0, 255), np.clip(a_clean, 0, 255)], axis=2).astype(np.uint8)
    return out.tobytes()

def main():
    t0 = time.time()
    dec = subprocess.Popen(
        ["ffmpeg", "-v", "error", "-i", str(SRC_VID), "-f", "rawvideo", "-pix_fmt", "rgb24", "-"],
        stdout=subprocess.PIPE
    )
    enc = subprocess.Popen(
        [
            "ffmpeg", "-y", "-v", "error",
            "-f", "rawvideo", "-pix_fmt", "rgba", "-s", f"{W}x{H}", "-r", "24", "-i", "-",
            "-vf", "fps=30",
            "-c:v", "libvpx-vp9", "-pix_fmt", "yuva420p", "-b:v", "2200k", "-crf", "24",
            "-g", "30", "-deadline", "realtime", "-cpu-used", "5", "-auto-alt-ref", "0", "-an",
            str(OUT_WEBM)
        ],
        stdin=subprocess.PIPE
    )

    fbytes = W * H * 3
    batch_size = 40
    done = 0
    prev_tail_mask = None

    with ProcessPoolExecutor(max_workers=2, initializer=_init_worker) as pool:
        while True:
            batch = []
            for _ in range(batch_size):
                buf = dec.stdout.read(fbytes)
                if len(buf) < fbytes:
                    break
                batch.append(buf)
            if not batch:
                break

            key_idxs = list(range(0, len(batch), 2))
            if key_idxs[-1] != len(batch) - 1:
                key_idxs.append(len(batch) - 1)
            key_masks = list(pool.map(_infer_small_mask, [batch[i] for i in key_idxs], chunksize=4))
            mmap = {idx: m for idx, m in zip(key_idxs, key_masks)}

            for i in range(len(batch)):
                if i in mmap:
                    m = mmap[i]
                else:
                    m = ((mmap[i - 1].astype(np.uint16) + mmap[min(len(batch) - 1, i + 1)].astype(np.uint16)) >> 1).astype(np.uint8)
                enc.stdin.write(clean_rgba_bytes(batch[i], m))

            done += len(batch)
            print(f"Processed {done} frames ({time.time()-t0:.1f}s)", flush=True)

    dec.wait()
    enc.stdin.close()
    rc = enc.wait()
    if rc != 0:
        raise RuntimeError(f"FFmpeg encode failed rc={rc}")
    print(f"DONE {OUT_WEBM} ({OUT_WEBM.stat().st_size} bytes) in {time.time()-t0:.1f}s", flush=True)

if __name__ == "__main__":
    main()
