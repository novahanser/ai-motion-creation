"""把几张自己的成图横着排成一张，每张下面写名字。只读原图。

用法：
  python3 -I contact_sheet.py <输出.jpg> <图1>=<名字1> <图2>=<名字2> ... [--高 1000] [--等面积] [--底 245,246,248]

默认每张缩到同一个高度。加 --等面积 时每张缩到同一个面积（等于「高×高」那么大），
横幅、竖幅、方幅放在一起时各占一样多的地方，上下居中。

未指定名称时用中性编号标注。只使用有权处理的图片。
"""
import sys

from PIL import Image, ImageDraw, ImageFont

Image.MAX_IMAGE_PIXELS = None
import os

# 标名字用的字体：先看环境变量 CJK_FONT，再试几个常见位置；都没有就用 Pillow 自带的（中文会显示成方框）。
_FONTS = [os.environ.get("CJK_FONT", ""),
          "/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc",
          "/usr/share/fonts/truetype/noto/NotoSansCJK-Regular.ttc",
          *(os.path.join(os.environ["WINDIR"], "Fonts", font) for font in ("msyh.ttc", "simhei.ttf") if os.environ.get("WINDIR")),
          "/System/Library/Fonts/PingFang.ttc", "/System/Library/Fonts/Hiragino Sans GB.ttc"]


def _font(size):
    for f in _FONTS:
        if f and os.path.exists(f):
            try:
                return ImageFont.truetype(f, size)
            except OSError:
                pass
    return ImageFont.load_default()


def main():
    args = sys.argv[1:]
    out = args[0]
    height = 1000
    bg = (245, 246, 248)
    equal_area = False
    items = []
    i = 1
    while i < len(args):
        if args[i] == "--高":
            height = int(args[i + 1])
            i += 2
        elif args[i] == "--底":
            bg = tuple(int(v) for v in args[i + 1].split(","))
            i += 2
        elif args[i] == "--等面积":
            equal_area = True
            i += 1
        else:
            path, _, name = args[i].partition("=")
            items.append((path, name or f"Image {len(items)+1}"))
            i += 1
    gap = round(height * 0.05)
    pad = round(height * 0.06)
    label_h = round(height * 0.08)
    font = _font(round(height * 0.034))
    ims = []
    for path, name in items:
        im = Image.open(path).convert("RGB")
        if equal_area:
            s = (height * height / (im.width * im.height)) ** 0.5
            size = (round(im.width * s), round(im.height * s))
        else:
            size = (round(im.width * height / im.height), height)
        ims.append((im.resize(size, Image.LANCZOS), name))
    row_h = max(im.height for im, _ in ims)
    total_w = pad * 2 + sum(im.width for im, _ in ims) + gap * (len(ims) - 1)
    sheet = Image.new("RGB", (total_w, pad * 2 + row_h + label_h), bg)
    d = ImageDraw.Draw(sheet)
    x = pad
    for im, name in ims:
        sheet.paste(im, (x, pad + (row_h - im.height) // 2))
        d.text((x, pad + row_h + round(label_h * 0.3)), name, fill=(40, 44, 52), font=font)
        x += im.width + gap
    sheet.save(out, quality=90)
    print("Saved", sheet.size)


if __name__ == "__main__":
    main()
