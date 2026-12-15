"""Place a real cut-out (lasagna tray) onto a styled backdrop with contact shadows.
usage: python composite.py photo.jpg mask.png backdrop.png out.jpg [scale] [cx] [cy]
cx, cy: centre of the cut-out in the frame, as fractions.
"""
import sys, cv2, numpy as np
photo, maskp, bgp, out = sys.argv[1:5]
scale = float(sys.argv[5]) if len(sys.argv) > 5 else 1.0
cx = float(sys.argv[6]) if len(sys.argv) > 6 else 0.5
cy = float(sys.argv[7]) if len(sys.argv) > 7 else 0.5
W, H = 1080, 1920
fg = cv2.imread(photo).astype(np.float32) / 255
m = cv2.imread(maskp, 0).astype(np.float32) / 255
m = cv2.GaussianBlur(np.clip((m - 0.35) / 0.3, 0, 1), (0, 0), 0.8)
# fill small gaps along the outline (e.g. where a thumb covered the foil rim)
bm = (m > 0.5).astype(np.uint8)
cnts, _ = cv2.findContours(bm, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
hull = np.zeros_like(bm); cv2.fillPoly(hull, [cv2.convexHull(max(cnts, key=cv2.contourArea))], 1)
gap = ((hull == 1) & (bm == 0)).astype(np.uint8)
if gap.sum() < 0.04 * bm.sum():
    img8 = (fg * 255).astype(np.uint8)
    fg = cv2.inpaint(img8, cv2.dilate(gap, np.ones((5, 5), np.uint8)), 9, cv2.INPAINT_TELEA).astype(np.float32) / 255
    m = np.maximum(m, cv2.GaussianBlur(gap.astype(np.float32), (0, 0), 0.8))
ys, xs = np.where(m > 0.5); x0, x1, y0, y1 = xs.min(), xs.max(), ys.min(), ys.max()
fg, m = fg[y0:y1 + 1, x0:x1 + 1], m[y0:y1 + 1, x0:x1 + 1]
fg = cv2.resize(fg, None, fx=scale, fy=scale, interpolation=cv2.INTER_LANCZOS4)
m = cv2.resize(m, None, fx=scale, fy=scale, interpolation=cv2.INTER_LINEAR)

bg = cv2.imread(bgp).astype(np.float32) / 255
bg = cv2.resize(bg, (W, H), interpolation=cv2.INTER_LANCZOS4)
bg = cv2.GaussianBlur(bg, (0, 0), 2.2)                        # soft focus backdrop
L = cv2.cvtColor(bg, cv2.COLOR_BGR2GRAY)
bg = np.clip(bg * (0.70 / max(np.median(L), 1e-3)), 0, 1)     # bright, airy like the reference
bg = bg * np.array([1.02, 1.0, 0.98], np.float32)             # neutral-cool grey

# place
canvas_m = np.zeros((H, W), np.float32); canvas_f = np.zeros((H, W, 3), np.float32)
h, w = m.shape; px, py = (int(cx) if cx < 0 else int(cx * W - w / 2)), int(cy * H - h / 2)   # cx < 0: left edge in px
sx0, sy0 = max(0, -px), max(0, -py); dx0, dy0 = max(0, px), max(0, py)
dx1, dy1 = min(W, px + w), min(H, py + h)
canvas_m[dy0:dy1, dx0:dx1] = m[sy0:sy0 + dy1 - dy0, sx0:sx0 + dx1 - dx0]
canvas_f[dy0:dy1, dx0:dx1] = fg[sy0:sy0 + dy1 - dy0, sx0:sx0 + dx1 - dx0]

# shadows: soft cast shadow + tight contact shadow
def shift(a, dx, dy): return cv2.warpAffine(a, np.float32([[1, 0, dx], [0, 1, dy]]), (W, H))
cast = cv2.GaussianBlur(shift(canvas_m, 36, 70), (0, 0), 34) * 0.55
contact = cv2.GaussianBlur(shift(canvas_m, 6, 14), (0, 0), 6) * 0.75
sh = 1 - np.clip(cast + contact, 0, 0.75)
bg = bg * sh[..., None]

# light wrap: let the backdrop tint the cut-out edge a little
edge = np.clip(canvas_m - cv2.erode(canvas_m, np.ones((9, 9), np.uint8)), 0, 1)[..., None]
fgc = canvas_f * (1 - 0.35 * edge) + cv2.GaussianBlur(bg, (0, 0), 6) * 0.35 * edge
a = canvas_m[..., None]
outimg = fgc * a + bg * (1 - a)

# unify: gentle vignette and shared grain
yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
d = ((xx - W / 2) / (W * 0.75)) ** 2 + ((yy - H / 2) / (H * 0.75)) ** 2
outimg *= np.clip(1.03 - 0.18 * d, 0.78, 1.03)[..., None]
outimg += np.random.default_rng(3).normal(0, 0.008, (H, W))[..., None]
cv2.imwrite(out, (np.clip(outimg, 0, 1) * 255 + 0.5).astype(np.uint8), [cv2.IMWRITE_JPEG_QUALITY, 94])
