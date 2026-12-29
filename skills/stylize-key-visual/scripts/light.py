"""Finishing helpers for flat key visuals: gradients without banding, a calmer ground round the lead, a point light, bloom,
soft (anti-aliased) mask edges, fine grain.
numpy + PIL only. img is always uint8 (H,W,3); every function returns a new array. Big blurs run on a reduced copy, ~1 s for 3000 px.

    from light import grain, point_light, quiet
    img = quiet(img, amount)                                                 # amount: (H,W) 0..1, one value for each strip or block of the ground
    img = point_light(img, 1420, 980, 180, (52, 84, 255), 0.50, power=1.9)   # one call per ring, the widest first
    img = grain(img, 0.012)                                                  # once, last
"""
import numpy as np
from PIL import Image, ImageFilter


def _blur(a, r):
    h, w = a.shape[:2]
    k = max(1, int(r // 6))
    im = Image.fromarray(a)
    if k > 1:
        im = im.resize((max(8, w // k), max(8, h // k)), Image.BOX)
    im = im.filter(ImageFilter.GaussianBlur(r / k))
    return np.asarray(im.resize((w, h), Image.BICUBIC) if k > 1 else im)


def ease(v, a, b):
    """0 below a, 1 above b, a soft slope between them (a > b turns it round)."""
    t = np.clip((np.asarray(v, np.float32) - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)


def luma(a):
    return (0.2126 * a[..., 0].astype(np.float32) + 0.7152 * a[..., 1] + 0.0722 * a[..., 2]) / 255


def gradient(h, w, stops, angle=90.0, seed=7):
    """stops: [(0..1, (r,g,b)), ...]; angle 0 = to the right, 90 = downwards. Mixed in linear light, dithered."""
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    a = np.deg2rad(angle)
    t = xx * np.cos(a) + yy * np.sin(a)
    t = (t - t.min()) / max(1e-6, float(t.max() - t.min()))
    pos = [p for p, _ in stops]
    lin = [(np.asarray(c, np.float64) / 255) ** 2.2 for _, c in stops]
    o = np.stack([np.interp(t, pos, [c[q] for c in lin]) for q in range(3)], -1) ** (1 / 2.2) * 255
    return np.clip(o + np.random.default_rng(seed).uniform(-0.9, 0.9, (h, w, 1)), 0, 255).astype(np.uint8)


def quiet(img, amount, low=0.50, high=0.955):
    """Make room for the lead without a rim or a shadow: squeeze the greys of its ground into low..high. amount: (H,W) 0..1, up to ~0.92.
    Coloured pixels and flat light areas stay as they are; a slight tint in near-black does not count as colour. Give amount piece by piece (a whole strip at a time, along the strip):
    a soft ring by distance alone reads as fog."""
    q = img.astype(np.float32) / 255
    top, bottom = q.max(2), q.min(2)
    k = amount * (1 - ease((top - bottom) / np.maximum(top, 0.2), 0.25, 0.5)) * (1 - ease((top + bottom) / 2, 0.79, 0.86))
    return np.clip((q + (low + (high - low) * q - q) * k[..., None]) * 255 + 0.5, 0, 255).astype(np.uint8)


def point_light(img, x, y, radius, colour, strength=1.0, mask=None, core=0.0, power=2.2):
    """One lamp's halo, screened on. Keep radius small: a wide weak halo over metal is fog, not light."""
    H, W = img.shape[:2]
    x0, y0, x1, y1 = max(0, int(x - radius)), max(0, int(y - radius)), min(W, int(x + radius) + 1), min(H, int(y + radius) + 1)
    yy, xx = np.mgrid[y0:y1, x0:x1].astype(np.float32)
    d = np.sqrt((xx - x) ** 2 + (yy - y) ** 2)
    a = np.clip(1 - np.maximum(0, d - core) / max(1.0, radius - core), 0, 1) ** power * strength
    if mask is not None:
        a = a * mask[y0:y1, x0:x1]
    o = img.copy()
    s = o[y0:y1, x0:x1].astype(np.float32) / 255
    s = 1 - (1 - s) * (1 - np.clip(a, 0, 1)[..., None] * np.asarray(colour, np.float32) / 255)
    o[y0:y1, x0:x1] = np.clip(s * 255 + 0.5, 0, 255).astype(np.uint8)
    return o


def bloom(img, threshold=0.90, radii=(10, 36, 110), amounts=(0.16, 0.12, 0.10), mask=None):
    k = np.clip((luma(img) - threshold) / max(1e-3, 1 - threshold), 0, 1)
    if mask is not None:
        k = k * mask
    src = np.clip(img.astype(np.float32) * k[..., None], 0, 255).astype(np.uint8)
    rest = 1 - img.astype(np.float32) / 255
    for r, q in zip(radii, amounts):
        rest *= 1 - _blur(src, r).astype(np.float32) / 255 * q
    return np.clip((1 - rest) * 255 + 0.5, 0, 255).astype(np.uint8)


def soft_edge(mask, radius=1.2, inset=0.0):
    """Turn a hard, jagged mask into an anti-aliased 0..1 one. inset > 0 pulls the edge in, < 0 pushes it out: pixels, up to twice the radius."""
    if abs(inset) > 2 * radius:
        raise ValueError("inset may not be more than twice the radius: raise the radius, or move the edge with pieces.grow first")
    a = (np.clip(mask.astype(np.float32), 0, 1) * 255).astype(np.uint8)
    b = np.asarray(Image.fromarray(a).filter(ImageFilter.GaussianBlur(radius))).astype(np.float32) / 255
    x = np.linspace(-3, 3, 601)                                  # the blurred edge turned back into a distance from the edge, in pixels
    bell = np.exp(-x * x / 2)
    return np.clip(np.interp(b, np.cumsum(bell) / bell.sum(), x * radius) - inset + 0.5, 0, 1).astype(np.float32)


def grain(img, amount=0.018, seed=11):
    """Fine monochrome grain: strongest in the mid tones, little in pure black and white. One layer over the whole sheet, last."""
    H, W = img.shape[:2]
    g = np.random.default_rng(seed).normal(0, 1, (H, W)).astype(np.float32)
    L = luma(img)
    k = 0.35 + 0.65 * np.clip(4 * L * (1 - L), 0, 1)
    return np.clip(img.astype(np.float32) + (g * k * amount * 255)[..., None] + 0.5, 0, 255).astype(np.uint8)
