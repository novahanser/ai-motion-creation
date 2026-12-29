#!/usr/bin/env python3
"""Did only the named places change? Compares two versions of the same picture pixel by pixel (PNG: a JPEG differs everywhere).

    python3 diff_check.py old.png rerun.png out.jpg --same                      # before you start: the old script must redraw the old picture exactly
    python3 diff_check.py old.png new.png out.jpg --allow allow.png             # white in allow.png = may change
    python3 diff_check.py old.png new.png out.jpg --box "title=200,300,900,700" --box "lead=1400,500,2100,980" [--pairs pairs.jpg]

out.jpg: the old picture darkened, changed pixels cyan, changed pixels outside the allowed places red, boxes yellow. Prints the counts and, if
anything changed outside, where (100 px squares). --pairs also saves each box twice at original size, old left, new right.
--limit 12: a pixel counts as changed when any channel moved by more than this; smaller moves are counted on a line of their own.
--same with --box or --allow: not one step of difference outside them. --spare 50: how many pixels outside are let through.
Exit code 1 when more than that changed outside, so a script can stop there."""
import argparse
import sys
import numpy as np
from PIL import Image, ImageDraw
Image.MAX_IMAGE_PIXELS = None


def changed(old, new, limit=12):
    """(H,W) bool. old, new: uint8 arrays of the same size."""
    if old.shape != new.shape:
        raise SystemExit(f"not the same size: {old.shape[1]}x{old.shape[0]} and {new.shape[1]}x{new.shape[0]}")
    m = np.zeros(old.shape[:2], bool)
    for y in range(0, len(old), 400):
        m[y:y + 400] = np.abs(old[y:y + 400].astype(np.int16) - new[y:y + 400]).max(-1) > limit
    return m


def compare(old, new, boxes=(), allow=None, limit=12):
    """boxes: [(name, (x0, y0, x1, y1)), ...]. Returns (picture, changed, outside); outside = changed pixels in no box and not in `allow`."""
    m = changed(old, new, limit)
    may = np.zeros_like(m) if allow is None else allow.copy()
    for _, (x0, y0, x1, y1) in boxes:
        may[y0:y1, x0:x1] = True
    out = m & ~may
    g = (old.astype(np.float32) @ np.array([0.0854, 0.2864, 0.0282], np.float32) + 14).astype(np.uint8)
    pic = np.stack([g] * 3, -1)
    pic[m], pic[out] = (60, 214, 220), (255, 40, 40)
    im = Image.fromarray(pic)
    d = ImageDraw.Draw(im)
    for name, b in boxes:
        d.rectangle(b, outline=(255, 210, 60), width=max(2, im.width // 800))
    return im, m, out


def pairs(old, new, boxes, gap=16):
    w, h = max(b[2] - b[0] for _, b in boxes) * 2 + gap * 3, sum(b[3] - b[1] + gap for _, b in boxes) + gap
    sheet, y = Image.new("RGB", (w, h), (58, 58, 60)), gap
    for _, (x0, y0, x1, y1) in boxes:
        sheet.paste(Image.fromarray(old[y0:y1, x0:x1]), (gap, y))
        sheet.paste(Image.fromarray(new[y0:y1, x0:x1]), (gap * 2 + x1 - x0, y))
        y += y1 - y0 + gap
    return sheet


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("old"), ap.add_argument("new"), ap.add_argument("out")
    ap.add_argument("--allow"), ap.add_argument("--box", action="append", default=[]), ap.add_argument("--pairs")
    ap.add_argument("--same", action="store_true", help="nothing may differ, not even by one step")
    ap.add_argument("--limit", type=int, default=12), ap.add_argument("--spare", type=int, default=50)
    a = ap.parse_args()
    if not 0 <= a.limit <= 255 or a.spare < 0:
        ap.error("limit must be 0 to 255 and spare cannot be negative")
    old, new = (np.asarray(Image.open(p).convert("RGB")) for p in (a.old, a.new))
    boxes = [(b.rsplit("=", 1)[0], tuple(int(v) for v in b.rsplit("=", 1)[1].split(","))) for b in a.box]
    allow = None if a.allow is None else np.asarray(Image.open(a.allow).convert("L")) > 127
    if allow is not None and allow.shape != old.shape[:2]:
        ap.error("mask and original dimensions must match")
    if any(not (0 <= x0 < x1 <= old.shape[1] and 0 <= y0 < y1 <= old.shape[0]) for _, (x0,y0,x1,y1) in boxes):
        ap.error("check that box bounds fall inside the image")
    im, m, out = compare(old, new, boxes, allow, 0 if a.same else a.limit)
    n = int(out.sum())
    print(f"changed {int(m.sum())} px ({m.mean() * 100:.2f}%), outside the named places {n}")
    if a.limit and not a.same:
        _, every, stray = compare(old, new, boxes, allow, 0)
        print(f"  moved by only 1 to {a.limit} steps of 255: {int(every.sum() - m.sum())} px, outside the named places {int(stray.sum()) - n}")
    for name, (x0, y0, x1, y1) in boxes:
        print(f"  {name}: {int(m[y0:y1, x0:x1].sum())}")
    if n:
        ys, xs = np.nonzero(out)
        cells, count = np.unique(np.stack([xs // 100, ys // 100], 1), axis=0, return_counts=True)
        for (gx, gy), c in sorted(zip(cells.tolist(), count.tolist()), key=lambda t: -t[1])[:8]:
            print(f"  outside: x {gx * 100}-{gx * 100 + 99}  y {gy * 100}-{gy * 100 + 99}: {c}")
    if im.width > 2000:
        im = im.resize((2000, im.height * 2000 // im.width), Image.LANCZOS)
    im.save(a.out, quality=90)
    if a.pairs and boxes:
        pairs(old, new, boxes).save(a.pairs, quality=92)
    return 1 if n > (0 if a.same else a.spare) else 0


if __name__ == "__main__":
    sys.exit(main())
