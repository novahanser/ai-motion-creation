#!/usr/bin/env python3
"""Draw a small picture with the helpers in this folder, using nothing but code: python3 selftest.py out.jpg  (~5 s).
The picture: a weight drops down a shaft and lands. It is drawn twice with the same draw(), the same seeds and the same order of layers;
the second time only the layers round the weight are swapped. Then diff_check proves that nothing outside the named box moved.
Top: after. Below: before, and the difference. Run make_images.py separately without --send for local task validation."""
import os
import sys
import time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from PIL import Image, ImageDraw
from diff_check import compare
from light import ease, gradient, grain, luma, point_light, quiet
from lines import AMBER, GREY, cable, pull_bars, smooth, step_repeat
from pieces import duotone, flat_tones, halftone, ink, line_screen, outline, over, place

H, W = 800, 1200
INK, PETROL, TEAL, SILVER, WHITE, PAPER = (20, 22, 26), (14, 58, 72), (22, 104, 124), (196, 202, 208), (250, 250, 248), (233, 235, 236)
LEAD, BOX = (770, 536), (570, 340, 970, 800)                    # where the weight hangs; the only place that may change


def rows(text, unit):
    """Block letters on a 5 x 5 grid, 0..1. Rectangles only, so the edges need no smoothing."""
    font = {"D": "11110 10001 10001 10001 11110", "R": "11110 10001 11110 10010 10001", "O": "01110 10001 10001 10001 01110", "P": "11110 10001 11110 10000 10000"}
    grid = np.hstack([np.pad(np.array([[int(v) for v in r] for r in font[c].split()]), ((0, 0), (0, 1))) for c in text])
    return grid.repeat(unit, 0).repeat(unit, 1).astype(np.float32)


def weight():
    """The weight in five flat tones, drawn large and jagged on purpose (a stand-in for a render); flat_tones brings it down with clean edges."""
    yy, xx = np.mgrid[0:900, 0:480].astype(np.float32)
    half = np.interp(yy, [0, 60, 61, 130, 131, 640, 641, 860, 899], [60, 60, 110, 110, 225, 225, 190, 26, 14])
    u = (xx - 240) / half                                        # -1 at the left edge of the turned body, 1 at the right
    lab = np.select([u < -0.80, u < -0.52, u < -0.24, u < -0.10, u < 0.30, u < 0.76], [1, 2, 4, 3, 2, 1], 0)
    band = (yy > 330) & (yy < 372) & (np.abs(u) < 0.86)
    lab[band] = 4
    a = np.zeros((900, 480, 4), np.uint8)
    a[..., :3] = np.array([INK, PETROL, TEAL, SILVER, WHITE], np.uint8)[lab]
    a[..., 3] = np.where(np.abs(u) < 1, 255, 0)
    return a


def draw(better):
    img = gradient(H, W, [(0, (240, 242, 243)), (1, (214, 218, 221))], 90)
    # 1 the shaft: upright strips, wide and narrow. The same seed both times, so every strip stays where it was
    rng, x, strips = np.random.default_rng(8), 420, []
    while x < 1120:
        w = int(rng.choice([4, 8, 20, 44, 90], p=[0.25, 0.25, 0.2, 0.18, 0.12]))
        img[:, x:x + w] = [INK, (112, 118, 124), (168, 173, 178), SILVER, PAPER][int(rng.integers(5))]
        strips.append((x, x + w))
        x += w + int(rng.integers(2, 9))
    # 2 swapped layer: the strips beside the weight are calmed, each as a whole and cut off straight. New random numbers come from a new generator
    if better:
        amount, own = np.zeros((H, W), np.float32), np.random.default_rng(1)
        for a, b in strips:
            amount[360 + 12 * int(own.integers(5)):, a:b] = 0.92 * (1 - ease(abs((a + b) / 2 - LEAD[0]), 80, 150))
        img = quiet(img, amount)
    # 3 the way it came: copies above it, each printed another way, the gaps growing
    big = weight()
    lead = flat_tones(big, [INK, PETROL, TEAL, SILVER, WHITE], width=112)
    v, al = luma(lead), lead[..., 3] / 255
    layer = lambda cover: np.dstack([np.full(lead.shape[:2] + (3,), INK, np.uint8), (np.clip(cover, 0, 1) * 255).astype(np.uint8)])
    ring = outline(lead, 2)
    copies = [layer(np.maximum(ring, line_screen(1 - v, 7) * al)), layer(np.maximum(ring, halftone(1 - v, 8) * al)), layer(ring)]
    step_repeat(img, copies, LEAD, first=100, ratio=1.25, angle=-90)
    # 4 the word: solid, in front of every line. A line behind it steps back into the ground as it comes near
    img[60:200, 40:400] = PETROL
    back = lambda x, y: 0.35 + 0.65 * ease(np.abs(y - 131), 40, 150)
    for k in range(3):
        cable(img, smooth([(230 + 14 * k, -20), (262 + 12 * k, 130), (340 + 8 * k, 262 - 8 * k), (430, 300 - 10 * k)]), 2, colour=(120, 126, 132), fade=back, ground=PETROL)
    img[272:308, 420:436] = INK                                  # the cap the thin lines end in
    cable(img, smooth([(150, -20), (190, 130), (330, 330), (540, 440), (580, 700)]), 13.5, ramp=GREY, fade=back, ground=PETROL)
    word, title = rows("DROP", 14), np.zeros((H, W), np.float32)
    title[96:96 + word.shape[0], 60:60 + word.shape[1]] = word
    ink(img, title, WHITE)
    # 5 the floor covers the end of the cable; one column of it is dragged left, every bar ending on the same line
    plate = np.zeros((150, 4), np.float32)
    for y0, y1, c in ((0, 16, WHITE), (16, 58, SILVER), (70, 84, WHITE), (84, 122, TEAL), (134, 150, SILVER)):
        plate[y0:y1] = c + (255,)
    img[640:] = INK
    pull_bars(img, plate, (560, 645), 60, widths=(3, 9), gaps=(0, 2))
    img[645:795, 560:][plate[:, 3] > 0] = plate[plate[:, 3] > 0][:, None, :3]
    # 6 the cable it hangs on, then the weight; before: grey on grey with jagged edges, after: its own tones, smooth
    cable(img, [(LEAD[0], -20), (LEAD[0], LEAD[1] - lead.shape[0] // 2 + 14)], 11.5, ramp=AMBER)
    if better:
        over(img, place(lead, LEAD, (H, W)))
    else:
        jagged = np.asarray(Image.fromarray(big).resize((lead.shape[1], lead.shape[0]), Image.NEAREST))
        over(img, place(duotone(jagged, (92, 97, 102), (128, 134, 139), (176, 181, 186)), LEAD, (H, W)))
    # 7 light, only where it touches down
    if better:
        img = point_light(img, LEAD[0], LEAD[1] + lead.shape[0] // 2, 110, (245, 163, 0), 0.8, core=8)
    return grain(img, 0.012)


if __name__ == "__main__":
    t0 = time.time()
    before, after = draw(False), draw(True)
    diff, m, outside = compare(before, after, [("weight", BOX)], limit=0)      # 0: not even one step of difference outside the box
    sheet = Image.new("RGB", (W, H + 8 + H // 2), (58, 58, 60))
    sheet.paste(Image.fromarray(after), (0, 0))
    for i, im in enumerate((Image.fromarray(before), diff)):
        sheet.paste(im.resize((W // 2 - 4, H // 2), Image.LANCZOS), (i * (W // 2 + 4), H + 8))
    out = sys.argv[1] if len(sys.argv) > 1 else "selftest.jpg"
    sheet.save(out, quality=92)
    print(f"changed {int(m.sum())} px, outside the named box {int(outside.sum())}")
    print("ok" if not outside.any() else "NOT ok", round(time.time() - t0, 1), "s")
    sys.exit(int(outside.any()))
