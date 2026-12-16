from pathlib import Path
from PIL import Image, ImageFilter
import numpy as np

vdir = Path(r"c:\Users\rockd\Downloads\promote\rockdash-live-reel\assets\visuals")
for p in sorted(vdir.glob("rd-beat*.jpg")):
    im = Image.open(p).convert("RGB")
    arr = np.asarray(im, dtype=np.float32)
    # Luminance max channel for dark-background punchout (preserves dark ink inside bright objects? Careful!)
    # Better: use flood-fill from image corners to only make EXTERNAL black background transparent, keeping internal black ink linework 100% opaque!
    from collections import deque
    h, w, _ = arr.shape
    lum = arr.max(axis=2)
    visited = np.zeros((h, w), dtype=bool)
    q = deque()
    for x in range(w):
        if lum[0, x] < 22: q.append((0, x)); visited[0, x] = True
        if lum[h-1, x] < 22: q.append((h-1, x)); visited[h-1, x] = True
    for y in range(h):
        if lum[y, 0] < 22: q.append((y, 0)); visited[y, 0] = True
        if lum[y, w-1] < 22: q.append((y, w-1)); visited[y, w-1] = True
    while q:
        cy, cx = q.popleft()
        for dy, dx in ((-1,0),(1,0),(0,-1),(0,1)):
            ny, nx = cy+dy, cx+dx
            if 0 <= ny < h and 0 <= nx < w and not visited[ny, nx] and lum[ny, nx] < 24:
                visited[ny, nx] = True
                q.append((ny, nx))
    alpha = np.where(visited, 0.0, 255.0).astype(np.uint8)
    alpha_img = Image.fromarray(alpha, mode="L").filter(ImageFilter.GaussianBlur(radius=1.5))
    # Also soft-fade outer 6% border just in case any glow touches edge
    yy, xx = np.ogrid[:h, :w]
    dist = np.maximum(np.abs(yy - h/2)/(h/2), np.abs(xx - w/2)/(w/2))
    edge_fade = np.clip((0.99 - dist) / 0.06, 0.0, 1.0)
    a_final = (np.asarray(alpha_img, dtype=np.float32) * edge_fade).astype(np.uint8)
    rgba = np.dstack([arr.astype(np.uint8), a_final])
    out_p = p.with_suffix(".png")
    Image.fromarray(rgba, mode="RGBA").save(out_p)
    print("Converted:", out_p.name)
