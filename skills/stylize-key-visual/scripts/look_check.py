#!/usr/bin/env python3
"""See a flat picture the way a stranger's eye does. For each image, one row: small size | greyscale | three tones only | where the colour is |
where it is busy | first look (local contrast). Prints a few numbers and the three spots that pull hardest. ~3 s per image, numpy + PIL only.

    python3 look_check.py sheet.jpg before=old.png after=new.png

Numbers (compare versions of the SAME picture, never use them as targets): dark/mid/light share of the three-tone map; mush = area that is
mid-grey on average and busy at the same time (nothing leads there); mass = largest three-tone area / second largest; colour = share of coloured
pixels; jag = share of hard edge corners without an in-between pixel (aliasing), counted only inside nine 360 px windows spread over the picture:
an edge outside them does not show; first look at x,y (original pixels), 1.00 = the strongest spot."""
import sys
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
Image.MAX_IMAGE_PIXELS = None


def grey(a):
    return (0.2126 * a[..., 0].astype(np.float32) + 0.7152 * a[..., 1] + 0.0722 * a[..., 2]) / 255


def blur(a, r):
    return np.asarray(Image.fromarray(np.clip(a * 255, 0, 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(r))).astype(np.float32) / 255


def areas(m, least=30):
    m, out = m.copy(), []
    h, w = m.shape
    for y in range(h):
        for x in range(w):
            if m[y, x]:
                stack, n = [(y, x)], 0
                m[y, x] = False
                while stack:
                    a, b = stack.pop()
                    n += 1
                    for c, d in ((a + 1, b), (a - 1, b), (a, b + 1), (a, b - 1)):
                        if 0 <= c < h and 0 <= d < w and m[c, d]:
                            m[c, d] = False
                            stack.append((c, d))
                if n >= least:
                    out.append(n)
    return out


def check(path, height=420):
    im = Image.open(path).convert("RGB")
    W, H = im.size
    corners, edges, b = 0, 0, min(360, W // 3, H // 3)
    for i in range(3):
        for j in range(3):
            x0, y0 = int((W - b) * (0.12 + 0.38 * i)), int((H - b) * (0.12 + 0.38 * j))
            g = grey(np.asarray(im.crop((x0, y0, x0 + b, y0 + b))))
            q = np.stack([g[:-1, :-1], g[:-1, 1:], g[1:, :-1], g[1:, 1:]])
            hi, lo = q.max(0), q.min(0)
            hard = (hi - lo) > 0.45
            pure = ((q > hi - 0.06) | (q < lo + 0.06)).all(0)
            n = (q > (hi + lo) / 2).sum(0)
            corners += int((hard & pure & ((n == 1) | (n == 3))).sum())
            edges += int(hard.sum())
    small = im.copy()
    small.thumbnail((900, 900), Image.LANCZOS)
    a = np.asarray(small)
    L = grey(a)
    mx, mn = a.max(2).astype(np.float32), a.min(2).astype(np.float32)
    S = np.where(mx > 30, (mx - mn) / np.maximum(mx, 1), 0)
    col = (S > 0.35) & (mx > 60)
    E = np.clip((np.abs(np.diff(L, axis=1, prepend=L[:, :1])) + np.abs(np.diff(L, axis=0, prepend=L[:1]))) * 2.2, 0, 1)
    busy, mean = blur(E, 9), blur(L, 14)
    k = np.asarray(Image.fromarray((mean * 255).astype(np.uint8)).resize((max(8, a.shape[1] // 12), max(8, a.shape[0] // 12)), Image.BOX)).astype(np.float32) / 255
    three = np.where(k < 0.30, 0, np.where(k > 0.68, 2, 1))
    ar = sorted(sum([areas(three == v) for v in (0, 1, 2)], []), reverse=True)
    c = S * (mx / 255)
    eye = blur(np.clip(np.abs(blur(L, 5) - blur(L, 34)) * 1.6 + np.clip(blur(c, 5) - blur(c, 40), 0, 1) * 0.9, 0, 1), 8)
    eye /= max(1e-6, eye.max())
    spots, rest = [], eye.copy()
    for _ in range(3):                                           # strongest spot, then the next one outside its neighbourhood
        y, x = np.unravel_index(int(rest.argmax()), rest.shape)
        spots.append((int((x + 0.5) * W / rest.shape[1]), int((y + 0.5) * H / rest.shape[0]), float(rest[y, x])))
        rest[max(0, y - 70):y + 70, max(0, x - 70):x + 70] = 0
    num = dict(dark=(k < 0.30).mean(), mid=((k >= 0.30) & (k <= 0.68)).mean(), light=(k > 0.68).mean(),
               mush=((mean > 0.28) & (mean < 0.62) & (busy > 0.30)).mean(), mass=ar[0] / ar[1] if len(ar) > 1 else 0.0, colour=col.mean(), jag=corners / max(1, edges))
    pic = lambda x: Image.fromarray(np.clip(x, 0, 255).astype(np.uint8)).convert("RGB")
    views = [small, pic(L * 255), pic(np.take(np.array([22, 128, 238]), three)).resize(small.size, Image.NEAREST),
             pic(np.where(col[..., None], a, L[..., None] * 60 + 150)), pic(busy * 2.2 * 255), pic(eye * 255)]
    return [v.resize((max(1, int(v.width * height / v.height)), height), Image.NEAREST if i == 2 else Image.LANCZOS) for i, v in enumerate(views)], num, spots


if __name__ == "__main__":
    if len(sys.argv) < 3:
        sys.exit(__doc__)
    rows = []
    for index, arg in enumerate(sys.argv[2:], 1):
        name, path = arg.split("=", 1) if "=" in arg else (f"Image {index}", arg)
        views, num, spots = check(path)
        rows.append(views)
        print(name, "  ".join(f"{k} {v:.2f}" if k == "mass" else f"{k} {v * 100:.1f}%" for k, v in num.items()))
        print("  first look at  " + "   ".join(f"{x},{y} ({v:.2f})" for x, y, v in spots), flush=True)
    width = max(sum(v.width + 8 for v in r) for r in rows) + 8
    sheet = Image.new("RGB", (width, len(rows) * 436 + 8), (58, 58, 60))
    for i, r in enumerate(rows):
        x = 8
        for v in r:
            sheet.paste(v, (x, i * 436 + 8))
            x += v.width + 8
    if sheet.width > 2400:
        sheet = sheet.resize((2400, int(sheet.height * 2400 / sheet.width)), Image.LANCZOS)
    sheet.save(sys.argv[1], quality=88)
