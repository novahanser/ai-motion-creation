"""碎度量：给几张图各出几个能互相比的「碎」的数。只当观察，不当制作目标。

用法：
  python3 -I fragment_measure.py <图…> [--短边 1200] [--窗 x0 y0 x1 y1]   # --窗 用缩放后的坐标，只量一块
  python3 -I fragment_measure.py --找最密 <图> [--短边 2400] [--边 800]       # 找边缘最密的一块，打印坐标

先把每张图缩到同一个短边（默认 1200），再量：
  强边密度   5×5 中值后，隔 6 像素亮度差大于 90 的像素占比。读成「硬的、反差大的边有多少」。
             颗粒噪点、低反差的照片纹理（布纹、暗部）大多过不了这一关。
  微块/小块/中块
             再缩到短边 600、5×5 中值，按亮度切成四档（暗、偏暗、偏亮、亮），数 4 连通的块。
             微块：面积占全图 0.003%–0.03%（边长约短边的 0.5%–1.7%）
             小块：0.03%–0.3%（约 1.7%–5.5%）
             中块：0.3%–3%（约 5.5%–17%）
             个数都折算到「短边 600 的正方形」那么大的面积，竖图横图能比。读成「看得出来的料片」的粗代理。
  碎面占比   面积小于全图 0.3% 的块合计盖住全图的比例。
  颗粒度     原图和 3×3 中值后的图亮度差大于 24 的像素占比。读成抖动、噪点、发丝线有多少。
  密中比     按短边 8 等分切方格，格里强边密度的最大值 ÷ 中位数。只是看疏密反差。

布纹、暗部噪点等照片纹理容易被拆成许多小块。先用中值滤波，再按亮度分成四档，可以减轻这类误差。

量不到的：块的「意思」（一片照片碎片和一块平涂在数上可能一样）；三维渲染的面和拼贴的片分不开；
颗粒噪点会抬高边缘密度和小块数，中值只能去掉一部分；字和发丝线会被算成很多小块；
层数（压了几层）完全量不到；亮度只切四档，亮度相近的相邻两片会被并成一块，数会偏少；细线、细网点、只差一档的纹先被中值滤掉，数不上。
默认缩到短边 1200；几张图要比，就用同一个 --短边。
只用 Pillow 和 numpy。
"""
import sys

import numpy as np
from PIL import Image, ImageFilter

Image.MAX_IMAGE_PIXELS = None


def load(path, short):
    im = Image.open(path).convert("RGB")
    w, h = im.size
    s = short / min(w, h)
    return im.resize((max(1, round(w * s)), max(1, round(h * s))), Image.LANCZOS)


def lum(im):
    a = np.asarray(im, dtype=np.float32)
    return 0.299 * a[..., 0] + 0.587 * a[..., 1] + 0.114 * a[..., 2]


def label(q):
    """q：二维整数色档。返回 4 连通的块标号（同色相连）。指针跳跃法，纯 numpy。"""
    h, w = q.shape
    lab = np.arange(h * w, dtype=np.int64).reshape(h, w)
    same_r = q[:, 1:] == q[:, :-1]
    same_d = q[1:, :] == q[:-1, :]
    for _ in range(2000):
        old = lab
        new = lab.copy()
        # 左右
        a = np.where(same_r, np.minimum(lab[:, 1:], lab[:, :-1]), lab[:, 1:])
        new[:, 1:] = np.minimum(new[:, 1:], a)
        b = np.where(same_r, np.minimum(lab[:, 1:], lab[:, :-1]), lab[:, :-1])
        new[:, :-1] = np.minimum(new[:, :-1], b)
        # 上下
        a = np.where(same_d, np.minimum(new[1:, :], new[:-1, :]), new[1:, :])
        new[1:, :] = np.minimum(new[1:, :], a)
        b = np.where(same_d, np.minimum(new[1:, :], new[:-1, :]), new[:-1, :])
        new[:-1, :] = np.minimum(new[:-1, :], b)
        flat = new.ravel()
        for _j in range(6):  # 指针跳跃
            flat = flat[flat]
        new = flat.reshape(h, w)
        if np.array_equal(new, old):
            break
        lab = new
    return lab


def strong_edges(im, thr=90.0, d=3):
    """强边：5×5 中值后，隔 2d 像素的亮度差大于 thr。颗粒和低反差的照片纹理大多过不了。"""
    L = lum(im.filter(ImageFilter.MedianFilter(5)))
    gx = np.zeros_like(L)
    gy = np.zeros_like(L)
    gx[:, d:-d] = np.abs(L[:, 2 * d:] - L[:, :-2 * d])
    gy[d:-d, :] = np.abs(L[2 * d:, :] - L[:-2 * d, :])
    return np.maximum(gx, gy) > thr


def measure(im):
    """im 已缩到短边 1200。"""
    w, h = im.size
    e = strong_edges(im)
    ed = e.mean()
    # 颗粒度
    L0 = lum(im)
    L1 = lum(im.filter(ImageFilter.MedianFilter(3)))
    grain = (np.abs(L0 - L1) > 24).mean()
    # 亮度四档的块：在短边 600 上做，5×5 中值后按亮度 64/128/192 切四档
    s2 = 600 / min(w, h)
    im2 = im.resize((round(w * s2), round(h * s2)), Image.LANCZOS).filter(ImageFilter.MedianFilter(5))
    q = np.digitize(lum(im2), [64, 128, 192]).astype(np.int32)
    lab = label(q)
    _, cnt = np.unique(lab, return_counts=True)
    frac = cnt / q.size
    per = (600 * 600) / q.size  # 折算到「短边 600 的正方形」那么大的面积
    r = {}
    for name, lo, hi in [("微块", 0.00003, 0.0003), ("小块", 0.0003, 0.003), ("中块", 0.003, 0.03)]:
        r[name] = ((frac >= lo) & (frac < hi)).sum() * per
    frag = cnt[frac < 0.003].sum() / q.size
    # 疏密（强边）
    g = 8
    t = min(w, h) // g
    vals = np.array([e[j * t:(j + 1) * t, i * t:(i + 1) * t].mean() for j in range(h // t) for i in range(w // t)])
    ratio = vals.max() / max(np.median(vals), 1e-3)
    return dict(强边密度=ed, 微块=r["微块"], 小块=r["小块"], 中块=r["中块"], 碎面占比=frag, 颗粒度=grain, 密中比=ratio)


def find_densest(path, short, side):
    im = load(path, short)
    e = strong_edges(im).astype(np.float32)
    h, w = e.shape
    ii = np.pad(e.cumsum(0).cumsum(1), ((1, 0), (1, 0)))
    best = None
    step = max(16, side // 10)
    for y in range(0, max(1, h - side + 1), step):
        for x in range(0, max(1, w - side + 1), step):
            v = ii[y + side, x + side] - ii[y, x + side] - ii[y + side, x] + ii[y, x]
            if best is None or v > best[0]:
                best = (v, x, y)
    v, x, y = best
    print(f"缩到短边 {short} 后尺寸 {w}x{h}；最密 {side}x{side} 窗 x{x} y{y} 边缘密度 {v / side / side:.3f}")


def main():
    args = sys.argv[1:]
    short = 1200
    win = None
    if "--找最密" in args:
        args.remove("--找最密")
        side = 800
        short = 2400
        if "--短边" in args:
            i = args.index("--短边"); short = int(args[i + 1]); del args[i:i + 2]
        if "--边" in args:
            i = args.index("--边"); side = int(args[i + 1]); del args[i:i + 2]
        for index, p in enumerate(args, 1):
            print(f"图 {index}", end=" ")
            find_densest(p, short, side)
        return
    if "--短边" in args:
        i = args.index("--短边"); short = int(args[i + 1]); del args[i:i + 2]
    if "--窗" in args:
        i = args.index("--窗"); win = tuple(int(v) for v in args[i + 1:i + 5]); del args[i:i + 5]
    if not args:
        raise SystemExit(__doc__)
    keys = None
    for index, p in enumerate(args, 1):
        im = load(p, short)
        if win:
            im = im.crop(win)
        r = measure(im)
        if keys is None:
            keys = list(r)
            print("| 图 | " + " | ".join(keys) + " |")
            print("|---" * (len(keys) + 1) + "|")
        name = f"图 {index}"
        print(f"| {name} | " + " | ".join(f"{r[k]:.3f}" if r[k] < 100 else f"{r[k]:.0f}" for k in keys) + " |", flush=True)


if __name__ == "__main__":
    main()
