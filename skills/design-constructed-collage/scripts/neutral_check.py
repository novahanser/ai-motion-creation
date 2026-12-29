"""量一张图的中性色冷暖、明暗跨度、强调色饱和。只读图。

用法：python3 -I neutral_check.py <图1> [<图2> ...]

长边缩到 800 px 再量（和 color_area.py 同一尺度）。
- 中性像素：HSV 饱和 < 0.25。
- 中性冷暖：中性像素的 (R-B) 平均，0—255 尺度。正 = 偏暖（黄褐），负 = 偏冷（蓝灰）。
- 中性饱和：中性像素的饱和中位数（越小越「干净」的灰）。
- 明暗跨度：Y' 的第 2、50、98 百分位（0—1）。p98-p2 越大，黑白拉得越开。
- 近白：Y' >= 0.93 占比；近黑：Y' <= 0.08 占比。
- 强调色：饱和 >= 0.25 且明度 >= 0.20 的像素，报占比、饱和中位数、明度中位数、平均色的十六进制。
"""
import sys

import numpy as np
from PIL import Image

Image.MAX_IMAGE_PIXELS = None


def load(p):
    im = Image.open(p).convert("RGB")
    s = 800 / max(im.size)
    if s < 1:
        im = im.resize((round(im.width * s), round(im.height * s)), Image.LANCZOS)
    return np.asarray(im).astype(np.float64)


def main():
    print("| 文件 | 中性冷暖(R-B) | 中性饱和中位 | Y' p2 / p50 / p98 | 近白% | 近黑% | 强调色% | 强调饱和中位 | 强调明度中位 | 强调平均色 |")
    print("|---|---|---|---|---|---|---|---|---|---|")
    for index, p in enumerate(sys.argv[1:], 1):
        a = load(p)
        n = a / 255
        mx = n.max(-1)
        mn = n.min(-1)
        sat = np.where(mx > 0, (mx - mn) / np.maximum(mx, 1e-9), 0)
        y = 0.2126 * n[..., 0] + 0.7152 * n[..., 1] + 0.0722 * n[..., 2]
        neu = sat < 0.25
        rb = (a[..., 0] - a[..., 2])[neu].mean() if neu.any() else float("nan")
        nsat = np.median(sat[neu]) if neu.any() else float("nan")
        p2, p50, p98 = np.percentile(y, [2, 50, 98])
        acc = (sat >= 0.25) & (mx >= 0.20)
        if acc.any():
            am = a[acc].mean(0)
            hx = "#%02X%02X%02X" % tuple(int(round(v)) for v in am)
            acs = f"{np.median(sat[acc]):.2f}"
            acv = f"{np.median(mx[acc]):.2f}"
        else:
            hx, acs, acv = "-", "-", "-"
        name = f"图 {index}"
        print(f"| {name} | {rb:+.1f} | {nsat:.3f} | {p2:.2f} / {p50:.2f} / {p98:.2f} | "
              f"{(y >= 0.93).mean()*100:.1f} | {(y <= 0.08).mean()*100:.1f} | {acc.mean()*100:.1f} | {acs} | {acv} | {hx} |")


if __name__ == "__main__":
    main()
