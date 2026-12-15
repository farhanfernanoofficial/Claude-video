"""Food-photography grade for the CHG NEW lasagna photos.

Look: bright, airy daylight; neutral-cool grey surroundings; golden, glossy,
saturated cheese and rich ragu that pop against them. Output 1080x1920 (9:16).
usage: python3 grade.py in.jpg out.jpg
"""
import sys, cv2, numpy as np

def food_mask(bgr):
    hsv = cv2.cvtColor(bgr, cv2.COLOR_BGR2HSV).astype(np.float32)
    h, s, v = hsv[..., 0], hsv[..., 1] / 255, hsv[..., 2] / 255
    golden = ((h >= 4) & (h <= 34) & (s > 0.22) & (v > 0.12))
    brown = ((h <= 22) | (h >= 172)) & (s > 0.35) & (v > 0.06)
    m = (golden | brown).astype(np.uint8) * 255
    k = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (15, 15))
    m = cv2.morphologyEx(m, cv2.MORPH_CLOSE, k)
    m = cv2.morphologyEx(m, cv2.MORPH_OPEN, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (7, 7)))
    return cv2.GaussianBlur(m, (0, 0), 9).astype(np.float32) / 255

def lum(x): return x[..., 2] * 0.299 + x[..., 1] * 0.587 + x[..., 0] * 0.114

def grade(src):
    img = cv2.imread(src)
    g = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
    rows = np.where(g.mean(1) > 12)[0]
    img = img[rows.min() + 2: rows.max() - 1]
    img = cv2.fastNlMeansDenoisingColored(img, None, 3, 3, 7, 21)
    img = cv2.resize(img, (1080, 1920), interpolation=cv2.INTER_LANCZOS4)
    m = food_mask(img)[..., None]
    x = img.astype(np.float32) / 255

    # white balance from the non-food, low-saturation surroundings -> neutral, slightly cool grey
    hsv = cv2.cvtColor(img, cv2.COLOR_BGR2HSV)
    bg = (m[..., 0] < 0.1) & (hsv[..., 1] < 70) & (hsv[..., 2] > 40)
    if bg.sum() > 5000:
        mean = x[bg].mean(0)                                 # B, G, R
        target = mean[1] * np.array([1.03, 1.0, 0.98])
        gains = 1 + 0.75 * (target / mean - 1)
        x *= gains

    # exposure: bright, airy surroundings
    L = lum(x)
    ref = np.median(L[bg]) if bg.sum() > 5000 else np.median(L)
    gain = np.clip(0.74 / max(ref, 1e-3), 0.95, 1.5)
    fl = np.clip(np.percentile(L[m[..., 0] > 0.5], 97), 0.3, 1) if (m > 0.5).sum() > 5000 else 1.0
    food_gain = np.clip(min(gain ** 0.5, 0.9 / fl), 0.92, 1.25)                # never push cheese into clipping
    x *= gain * (1 - m) + food_gain * m
    x = np.where(x > 0.78, 0.78 + 0.2 * (1 - np.exp(-(x - 0.78) / 0.2)), x)   # soft highlight shoulder
    x = 0.025 + x * 0.965                                                         # gentle matte lift

    # food: golden, glossy, saturated, crisp
    hsvf = cv2.cvtColor(np.clip(x, 0, 1).astype(np.float32), cv2.COLOR_BGR2HSV)
    hsvf[..., 1] = np.clip(hsvf[..., 1] * (1 + 0.12 * m[..., 0]) * (1 - 0.18 * (1 - m[..., 0])), 0, 1)
    x = cv2.cvtColor(hsvf, cv2.COLOR_HSV2BGR)
    warm = np.array([0.97, 1.0, 1.02], np.float32)                                # B, G, R
    x = x * (1 + (warm - 1) * m)
    x = x * (1 - m) + np.power(np.clip(x, 0, 1), 0.96) * m                         # open up cheese midtones
    blur = cv2.GaussianBlur(x, (0, 0), 14)
    x = x + 0.45 * (x - blur) * m                                                 # clarity on the food
    L = lum(x)[..., None]
    gloss = np.clip((L - 0.55) / 0.25, 0, 1) * np.clip((0.9 - L) / 0.1, 0, 1) * m
    x = x + 0.05 * gloss                                                          # juicier highlights
    sh = np.clip((0.28 - L) / 0.28, 0, 1) * m
    x = x * (1 - 0.08 * sh)                                                       # rich browned spots

    # finish: fine sharpening, soft light vignette, film grain
    x = np.clip(x, 0, 1)
    x = x + 0.45 * (x - cv2.GaussianBlur(x, (0, 0), 1.1))
    h, w = x.shape[:2]
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    d = ((xx - w / 2) / (w * 0.7)) ** 2 + ((yy - h * 0.5) / (h * 0.7)) ** 2
    x *= np.clip(1.03 - 0.16 * d, 0.8, 1.03)[..., None]
    x += np.random.default_rng(1).normal(0, 0.006, x.shape[:2])[..., None]
    return (np.clip(x, 0, 1) * 255 + 0.5).astype(np.uint8)

if __name__ == '__main__':
    cv2.imwrite(sys.argv[2], grade(sys.argv[1]), [cv2.IMWRITE_JPEG_QUALITY, 94])
