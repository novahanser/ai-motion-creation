"""从一张图里按原像素裁一小块另存，供放大细看、数个数。默认存到当前目录下的 crops/，用 --出 换目录。

用法：
  python3 -I crop_window.py <图的路径> <x0> <y0> <x1> <y1> [--放大 2] [--出 目录]
坐标是这张图自己的像素，左上角为原点，右、下不含。
只读原图；不调色、不锐化。--放大 只做整数倍的最近邻放大（每个像素变成方块），不是补图。
用输出文件的尺寸和裁框坐标核对结果。
"""
import os
import sys

from PIL import Image

Image.MAX_IMAGE_PIXELS = None
OUT_DIR = os.path.join(os.getcwd(), "crops")


def main() -> None:
    args = sys.argv[1:]
    scale = 1
    if "--放大" in args:
        i = args.index("--放大")
        scale = int(args[i + 1])
        del args[i:i + 2]
    out_dir = OUT_DIR
    if "--出" in args:
        i = args.index("--出")
        out_dir = os.path.abspath(args[i + 1])
        del args[i:i + 2]
    if not args:
        raise SystemExit(__doc__)
    # 四个坐标可以分开写，也可以合在一个参数里（用空格或逗号隔开）
    nums = []
    for a in args[1:]:
        nums.extend(v for v in a.replace(",", " ").split() if v)
    if len(nums) != 4 or scale not in (1, 2, 3, 4):
        raise SystemExit(f"参数不对：要一张图的路径加四个坐标 x0 y0 x1 y1，收到的坐标是 {nums}。\n" + __doc__)
    src = os.path.abspath(args[0])
    try:
        x0, y0, x1, y1 = (int(round(float(v))) for v in nums)
    except ValueError:
        raise SystemExit(f"坐标要是数字，收到的是 {nums}")
    with Image.open(src) as im:
        w, h = im.size
        x0, y0 = max(0, x0), max(0, y0)
        x1, y1 = min(w, x1), min(h, y1)
        if x1 <= x0 or y1 <= y0:
            raise SystemExit(f"裁框是空的；这张图是 {w}x{h}")
        piece = im.convert("RGB").crop((x0, y0, x1, y1))
    if scale > 1:
        piece = piece.resize((piece.width * scale, piece.height * scale), Image.NEAREST)
    os.makedirs(out_dir, exist_ok=True)
    stem = "crop"
    name = f"{stem}__x{x0}_y{y0}_x{x1}_y{y1}" + (f"_放大{scale}" if scale > 1 else "") + ".png"
    out = os.path.join(out_dir, name)
    piece.info.clear()
    n = 0
    while True:
        try:
            with open(out, "xb") as stream:
                piece.save(stream, format="PNG")
            break
        except FileExistsError:
            n += 1
            out = os.path.join(out_dir, name[:-4] + f"_{n}.png")
    print(f"原图 {w}x{h}；裁框 x {x0}–{x1}，y {y0}–{y1}；输出 {piece.width}x{piece.height}")
    print("Saved", os.path.basename(out))


if __name__ == "__main__":
    main()
