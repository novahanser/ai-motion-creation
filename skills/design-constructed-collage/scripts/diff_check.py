# 两张同尺寸的图逐像素比，看改动落在哪。
# 用法：python3 -I diff_check.py <旧图> <新图> [名=x0,y0,x1,y1 ...] [--存 差值图路径] [--阈 12]
# RGB 任一通道差 > 阈 算变了；打印总数、每个点名框里的数、点名以外的数和它们的外接框。
# 两张大图各占几十到一两百兆内存，一次只比一对。
import sys
import numpy as np
from PIL import Image, ImageChops

Image.MAX_IMAGE_PIXELS = None


def main():
    a = sys.argv[1:]
    if len(a) < 2:
        print(__doc__ or "用法见文件开头"); return
    旧, 新 = a[0], a[1]
    框 = []; 存 = None; 阈 = 12
    i = 2
    while i < len(a):
        if a[i] == "--存": 存 = a[i + 1]; i += 2; continue
        if a[i] == "--阈": 阈 = int(a[i + 1]); i += 2; continue
        名, 值 = a[i].split("=")
        框.append((名, tuple(int(v) for v in 值.split(","))))
        i += 1
    A = Image.open(旧).convert("RGB"); B = Image.open(新).convert("RGB")
    if A.size != B.size:
        print("尺寸不一样", A.size, B.size); return
    m = np.asarray(ImageChops.difference(A, B)).max(axis=2) > 阈
    总 = int(m.sum())
    print(f"尺寸 {A.size}　变了的像素 {总}（{总 / m.size * 100:.2f}%）")
    if 总:
        ys, xs = np.nonzero(m)
        print(f"全部改动的外接框 x {xs.min()}—{xs.max()}  y {ys.min()}—{ys.max()}")
    剩 = m.copy()
    for 名, (x0, y0, x1, y1) in 框:
        n = int(m[y0:y1, x0:x1].sum())
        print(f"  {名} ({x0},{y0})—({x1},{y1})：{n}")
        剩[y0:y1, x0:x1] = False
    if 框:
        r = int(剩.sum())
        print(f"点名以外：{r}")
        if r:
            ys, xs = np.nonzero(剩)
            print(f"  外接框 x {xs.min()}—{xs.max()}  y {ys.min()}—{ys.max()}")
            # 按 200 px 的格子报哪几格有改动
            H, W = 剩.shape
            格 = {}
            for gy in range(0, H, 200):
                for gx in range(0, W, 200):
                    c = int(剩[gy:gy + 200, gx:gx + 200].sum())
                    if c: 格[(gx, gy)] = c
            for (gx, gy), c in sorted(格.items(), key=lambda t: -t[1])[:20]:
                print(f"    格 ({gx},{gy})：{c}")
    if 存:
        Image.fromarray((m * 255).astype(np.uint8)).save(存)
        print("已保存差值图")


if __name__ == "__main__":
    main()
