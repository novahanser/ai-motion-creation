"""Cut-out pieces (photographed, rendered or generated RGBA) into a picture: clean the alpha, set the tones, place, print in one colour,
as dots, lines, an outline or a few flat tones with clean edges; leave room round a big piece; cut up a sheet of small parts. numpy + PIL only.

    from pieces import duotone, flat_tones, grow, halftone, ink, load, over, place
    p = load("plug.png", width=300)                                      # contrast set, neutral where there is no colour
    layer = place(duotone(p, INK, GREY, PAPER), (898, 1400), (H, W))     # printed in the picture's own greys, centred on the canvas
    room = 1 - grow(layer[..., 3] / 255, 20)                             # 0 on the piece and 20 px round it: mask for what passes behind
    over(img, layer)
    part = flat_tones(render, [INK, NAVY, BLUE, SILVER, WHITE], width=900)      # a render already split into five flat colours
"""
import numpy as np
from PIL import Image, ImageFilter


def metal(a, black=0.06, span=0.86, curve=0.28, cool=(0.985, 0.99, 1.03)):
    """Pull the metal's two ends apart (near-black to white) and make everything that carries no colour neutral-cool."""
    v = np.clip((a[..., :3].astype(np.float32) / 255 - black) / span, 0, 1)
    v = v + curve * (v - 0.5) * 4 * v * (1 - v)
    g = v.mean(2, keepdims=True)
    sat = np.clip((v.max(2, keepdims=True) - v.min(2, keepdims=True)) * 5 - 0.35, 0, 1)
    v = v * sat + g * np.asarray(cool, np.float32) * (1 - sat)
    o = a.copy()
    o[..., :3] = np.clip(v * 255, 0, 255).astype(np.uint8)
    return o


def load(path, width=None, height=None, rotate=0.0, box=None, flip=False, tone=True):
    """tone=True is for metal; for wood, cloth, skin pass tone=False and print the piece with duotone()."""
    im = Image.open(path).convert("RGBA")
    if box:
        im = im.crop(tuple(int(max(0, v)) for v in box))
    if flip:
        im = im.transpose(Image.FLIP_LEFT_RIGHT)
    f = height / im.height if height else (width / im.width if width else 1.0)
    im = im.resize((max(2, int(im.width * f)), max(2, int(im.height * f))), Image.LANCZOS)
    if rotate:
        im = im.rotate(rotate, Image.BICUBIC, expand=True)
    a = np.asarray(im).copy()
    a[..., 3] = (np.clip((a[..., 3].astype(np.float32) - 14) / 230, 0, 1) * 255).astype(np.uint8)      # below 14: haze, gone; above 244: solid
    return metal(a) if tone else a


def place(a, centre, shape, blur=0.0):
    H, W = shape
    o = np.zeros((H, W, 4), np.uint8)
    h, w = a.shape[:2]
    x0, y0 = int(round(centre[0] - w / 2)), int(round(centre[1] - h / 2))
    xa, ya, xb, yb = max(0, x0), max(0, y0), min(W, x0 + w), min(H, y0 + h)
    if xb > xa and yb > ya:
        o[ya:yb, xa:xb] = a[ya - y0:yb - y0, xa - x0:xb - x0]
    if blur > 0:                                                 # premultiplied, so no dark fringe
        f = o.astype(np.float32)
        f[..., :3] *= f[..., 3:] / 255
        g = np.asarray(Image.fromarray(f.astype(np.uint8), "RGBA").filter(ImageFilter.GaussianBlur(blur))).astype(np.float32)
        o = np.dstack([np.clip(g[..., :3] / np.maximum(g[..., 3:], 1) * 255, 0, 255), g[..., 3]]).astype(np.uint8)
    return o


def over(img, layer, mask=None, opacity=1.0):
    a = layer[..., 3:4].astype(np.float32) / 255 * opacity
    if mask is not None:
        a = a * mask[..., None]
    img[:] = (img + (layer[..., :3].astype(np.float32) - img) * a + 0.5).astype(np.uint8)
    return img


def ink(img, amount, colour):
    """amount: (H,W) 0..1; colour: one colour or an (H,W,3) image."""
    a = amount.astype(np.float32)[..., None]
    img[:] = (img + (np.asarray(colour, np.float32) - img) * a + 0.5).astype(np.uint8)
    return img


def duotone(a, dark, mid, light, gamma=0.95):
    """Print the piece between the picture's own colours: by luminance from dark through mid to light."""
    L = np.clip((0.299 * a[..., 0].astype(np.float32) + 0.587 * a[..., 1] + 0.114 * a[..., 2]) / 255, 0, 1)[..., None] ** gamma
    c = [np.asarray(v, np.float32) for v in (dark, mid, light)]
    rgb = np.where(L < 0.5, c[0] + (c[1] - c[0]) * (L / 0.5), c[1] + (c[2] - c[1]) * ((L - 0.5) / 0.5))
    return np.dstack([rgb, a[..., 3]]).astype(np.uint8)


def flat(a, colour):
    o = a.copy()
    o[..., :3] = colour
    return o


def halftone(v, cell=8):
    """Round dots on a straight square grid, one per cell, as big as the mean of v (0..1) in that cell. Returns 0..1 coverage, anti-aliased."""
    h, w = v.shape
    n, m = -(-h // cell), -(-w // cell)
    q = np.pad(v.astype(np.float32), ((0, n * cell - h), (0, m * cell - w)), mode="edge").reshape(n, cell, m, cell).mean((1, 3))
    g = q.repeat(cell, 0).repeat(cell, 1)[:h, :w]
    c = (np.arange(max(h, w)) % cell) + 0.5 - cell / 2
    d = np.hypot(c[:h, None], c[None, :w])
    return np.clip(np.sqrt(np.clip(g, 0, 1) / np.pi) * cell * 1.12 - d + 0.5, 0, 1) * (g > 0.03)


def line_screen(v, cell=6):
    """Horizontal lines, one per `cell` rows, as thick as v (0..1) is high along that row. Returns 0..1 coverage, anti-aliased."""
    h = v.shape[0]
    u = np.asarray(Image.fromarray((np.clip(v, 0, 1) * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(cell * 0.6))).astype(np.float32) / 255
    mid = np.clip((np.arange(h) // cell + 0.5) * cell, 0, h - 1)
    g = u[mid.astype(int)]
    return np.clip(g * cell * 0.46 - np.abs(np.arange(h) + 0.5 - mid)[:, None] + 0.5, 0, 1) * (g > 0.05)


def outline(a, width=2):
    """The piece as a line drawing: 0..1 ring of even width just inside its own edge. a: (h,w,4) or an (h,w) 0..1 mask."""
    m = a[..., 3].astype(np.float32) / 255 if a.ndim == 3 else a.astype(np.float32)
    p = int(np.ceil(width)) + 2
    return np.clip(m - (1 - grow(1 - np.pad(m, p), width))[p:-p, p:-p], 0, 1)


def flat_tones(a, colours, width=None, sigma=0.7, grid=3):
    """Resize a piece drawn in a few flat colours and keep its edges smooth. Every pixel goes to the nearest of `colours`; each colour's area
    is blurred a little (sigma, source pixels) and the areas vote on a grid three times finer than the result, which is then averaged down.
    The shape does not change; hairs thinner than sigma go. Give it the piece at the final size or larger: enlarging shows the source's steps."""
    h, w = a.shape[:2]
    W = int(width or w)
    H = max(1, int(round(h * W / w)))
    pal = np.asarray(colours, np.float32)
    lab = np.argmin(np.stack([((a[..., :3].astype(np.float32) - q) ** 2).sum(-1) for q in pal]), 0)
    lab[a[..., 3] < 128] = len(pal)                              # the last label is "outside"
    best, fine = np.zeros((H * grid, W * grid), np.uint8), np.full((H * grid, W * grid), len(pal), np.uint8)
    for i in range(len(pal) + 1):
        m = Image.fromarray(((lab == i) * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(sigma))
        v = np.asarray(m.resize((W * grid, H * grid), Image.BICUBIC))
        win = v > best
        best[win], fine[win] = v[win], i
    share = np.stack([(fine == i).reshape(H, grid, W, grid).mean((1, 3)) for i in range(len(pal))], -1).astype(np.float32)
    n = share.sum(-1, keepdims=True)
    return np.dstack([(share @ pal) / np.maximum(n, 1e-6), n * 255 + 0.5]).clip(0, 255).astype(np.uint8)      # colour is averaged inside the piece only


def offset(a, dx, dy):
    o = np.zeros_like(a)
    h, w = a.shape[:2]
    o[max(0, dy):h + min(0, dy), max(0, dx):w + min(0, dx)] = a[max(0, -dy):h + min(0, -dy), max(0, -dx):w + min(0, -dx)]
    return o


def grow(mask, r):
    """Round dilation of a 0..1 mask. A MaxFilter is square and cuts every tip flat; a handful of directions turns a thin tip into a comb.
    So: discs of offsets, neighbours no more than a pixel apart."""
    q = (np.clip(mask, 0, 1) * 255).astype(np.uint8)
    h, w = q.shape
    ys, xs = np.nonzero(q.max(1) > 2)[0], np.nonzero(q.max(0) > 2)[0]
    if not len(ys):
        return q.astype(np.float32) / 255
    p = int(np.ceil(r)) + 1
    y0, y1, x0, x1 = max(0, ys[0] - p), min(h, ys[-1] + p + 1), max(0, xs[0] - p), min(w, xs[-1] + p + 1)
    src = np.pad(q[y0:y1, x0:x1], p)
    big = q[y0:y1, x0:x1].copy()
    steps = {(int(round(r * f * np.cos(t))), int(round(r * f * np.sin(t)))) for f in (1, 0.75, 0.5, 0.25) for t in np.arange(0, 2 * np.pi, 1 / max(1.0, r * f))}
    for dx, dy in steps:
        np.maximum(big, src[p + dy:p + dy + big.shape[0], p + dx:p + dx + big.shape[1]], out=big)
    out = q.copy()
    out[y0:y1, x0:x1] = big
    return out.astype(np.float32) / 255


def ink_ring(layer, width):
    """0..1 mask of a ring just outside the piece: even width, hard edge. Print it in the ground's dark colour where a piece lies on its like."""
    al = layer[..., 3].astype(np.float32) / 255
    return np.clip(grow(al, width) - al, 0, 1)


def split_sheet(path, rows=2, cell=8, least=12, solid=100, margin=12):
    """Boxes of the separate parts on a sheet with a transparent ground, row by row, left to right. The parts must not touch each other.
    A cell (cell x cell pixels) belongs to a part when its mean alpha is above `solid`: generated sheets often carry a wide haze of alpha 14-60
    that would tie neighbours together. `least` cells or fewer are left out as dust (12 cells of 8 px: about 28 x 28 px). Count the boxes."""
    a = np.asarray(Image.open(path).convert("RGBA"))[..., 3]
    h, w = a.shape
    m = np.asarray(Image.fromarray(a).resize((w // cell, h // cell), Image.BOX)) > solid
    m = m.copy()
    found = []
    for y in range(m.shape[0]):
        for x in range(m.shape[1]):
            if not m[y, x]:
                continue
            stack, pts = [(y, x)], []
            m[y, x] = False
            while stack:
                c, d = stack.pop()
                pts.append((c, d))
                for e, f in ((c + 1, d), (c - 1, d), (c, d + 1), (c, d - 1)):
                    if 0 <= e < m.shape[0] and 0 <= f < m.shape[1] and m[e, f]:
                        m[e, f] = False
                        stack.append((e, f))
            if len(pts) > least:
                q = np.array(pts)
                found.append((q[:, 1].min() * cell - margin, q[:, 0].min() * cell - margin, (q[:, 1].max() + 1) * cell + margin, (q[:, 0].max() + 1) * cell + margin))
    return sorted(found, key=lambda b: (int((b[1] + b[3]) / 2 / h * rows), b[0]))
