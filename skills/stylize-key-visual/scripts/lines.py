"""Lines with a body, and shapes dragged along one straight direction: a lit cable, bars pulled out of one row or column of pixels,
copies of a piece trailing behind it step by step. numpy + PIL only. img is always uint8 (H,W,3) and is changed in place.

    from lines import GREY, cable, pull_bars, smooth, step_repeat
    cable(img, smooth([(80, 60), (240, 520), (700, 700)]), 21.5, ramp=GREY)                    # a round, lit cable
    cable(img, path, 3, colour=(176, 179, 183))                                                # a thin flat line
    pull_bars(img, img[900, 300:640].copy(), (300, 901), 1400, vertical=True, fade=(0.35, 0.7))   # one row of pixels pulled straight down
    step_repeat(img, [near, next, far], (1400, 500), first=80, ratio=1.35, angle=9)            # copies trailing behind the real piece
"""
import numpy as np

from pieces import over, place

# Five stops from the side in shade to the side in light. The middle stop is the colour the palette asks for; the others move around it.
GREY = [(0, (92, 95, 100)), (0.30, (140, 143, 148)), (0.58, (184, 187, 191)), (0.88, (203, 206, 209)), (1, (222, 224, 225))]
AMBER = [(0, (176, 108, 0)), (0.30, (218, 141, 0)), (0.58, (245, 163, 0)), (0.90, (252, 176, 26)), (1, (255, 204, 104))]


def smooth(points, per=24):
    """Curve through the points (Catmull-Rom), `per` samples between two of them. No visible corners at the bends."""
    p = np.asarray(points, np.float64)
    q = np.vstack([2 * p[0] - p[1], p, 2 * p[-1] - p[-2]])
    t = (np.arange(per) / per)[:, None]
    out = [0.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t ** 2 + (3 * b - a - 3 * c + d) * t ** 3)
           for a, b, c, d in zip(q[:-3], q[1:-2], q[2:-1], q[3:])]
    return np.vstack(out + [p[-1:]]).astype(np.float32)


def cable(img, points, width, colour=None, ramp=None, fade=None, ground=(0, 0, 0), light=(-0.38, -0.62, 0.69)):
    """One strand. Every pixel is measured against the centre line, so the edge is anti-aliased and the width is even in every direction.
    ramp: shade it as a round tube (stops as in GREY); colour: one flat colour instead. The dark sides make a tube look thinner: add ~1.5 px.
    points: pixel edges, not pixel centres. To redraw a line that Pillow drew at (x, y), pass (x + 0.5, y + 0.5) or it moves by half a pixel.
    fade(x, y) -> 0..1: how much of the colour is left there; the rest turns into `ground`. The strand stays opaque, it only steps back.
    On a flat ground give its colour; over a photograph pass ground=None and the strand turns transparent instead of into a flat stripe.
    Both ends are round and lie open: hide them under a hand, a cap, a hole, or run them out of the picture."""
    p = np.asarray(points, np.float32)
    p = p[np.concatenate([[True], np.hypot(*np.diff(p, axis=0).T) > 1e-3])]
    H, W = img.shape[:2]
    r = width / 2
    m = int(np.ceil(r + 2))
    x0, y0, x1, y1 = max(0, int(p[:, 0].min()) - m), max(0, int(p[:, 1].min()) - m), min(W, int(p[:, 0].max()) + m + 1), min(H, int(p[:, 1].max()) + m + 1)
    if len(p) < 2 or x1 <= x0 or y1 <= y0:
        return img
    dist, lit = np.full((y1 - y0, x1 - x0), 1e6, np.float32), np.zeros((y1 - y0, x1 - x0), np.float32)
    lx, ly, lz = np.asarray(light, np.float32) / np.linalg.norm(light)
    for a, b in zip(p[:-1], p[1:]):
        xa, ya = max(x0, int(min(a[0], b[0])) - m), max(y0, int(min(a[1], b[1])) - m)
        xb, yb = min(x1, int(max(a[0], b[0])) + m + 1), min(y1, int(max(a[1], b[1])) + m + 1)
        if xb <= xa or yb <= ya:
            continue
        x, y = np.arange(xa, xb, dtype=np.float32)[None, :] + 0.5, np.arange(ya, yb, dtype=np.float32)[:, None] + 0.5
        d = b - a
        t = np.clip(((x - a[0]) * d[0] + (y - a[1]) * d[1]) / float(d @ d), 0, 1)
        ex, ey = x - a[0] - t * d[0], y - a[1] - t * d[1]
        e = np.sqrt(ex * ex + ey * ey)
        box = (slice(ya - y0, yb - y0), slice(xa - x0, xb - x0))
        near = e < dist[box]
        dist[box][near] = e[near]
        if ramp is not None:                                     # normal of a round tube: how far off the centre line, over the radius
            ux, uy = ex / r, ey / r
            lit[box][near] = (ux * lx + uy * ly + np.sqrt(np.clip(1 - ux * ux - uy * uy, 0, 1)) * lz)[near]
    if ramp is not None:
        v = np.clip((lit + 0.18) / 1.18, 0, 1)
        c = np.stack([np.interp(v, [s for s, _ in ramp], [q[k] for _, q in ramp]) for k in range(3)], -1)
    else:
        c = np.broadcast_to(np.asarray(colour, np.float32), dist.shape + (3,))
    cover = np.clip(r + 0.5 - dist, 0, 1)
    if fade is not None:
        yy, xx = np.mgrid[y0:y1, x0:x1].astype(np.float32)
        left = np.clip(fade(xx, yy), 0, 1)
        if ground is None:
            cover = cover * left
        else:
            g = np.asarray(ground, np.float32)
            c = g + (c - g) * left[..., None]
    s = img[y0:y1, x0:x1]
    s[:] = np.clip(s + (c - s) * cover[..., None] + 0.5, 0, 255).astype(np.uint8)
    return img


def pull_bars(img, line, origin, stop, vertical=False, widths=(1, 4), gaps=(1, 6), lengths=(1.0, 1.0), density=1.0, one_colour=False,
              fade=(1.0, 1.0), ground=(0, 0, 0), mask=None, seed=5):
    """Drag one row or column of colours straight out of a thing, as separate hard-edged bars.
    line: colours along the cut, (N,3) or (N,4), copied out of the picture or of a cut-out; where its alpha is 0 the ground shows between bars.
    origin: (x, y) of line[0]. stop: the x (the y, if vertical) that the longest bar reaches; it may lie on either side of the origin.
    lengths: each bar's length as a share of the whole way. (1, 1): all end flush on `stop`; (0.15, 1): a ragged tail.
    one_colour: a bar takes the colour of its middle pixel; otherwise every pixel of the cut keeps its own.
    fade: range of what is left of the colour at the far end, the rest turns into `ground`. mask: (H,W) 0..1, where bars may be seen."""
    line = np.asarray(line, np.float32)
    al = line[:, 3] / 255 if line.shape[1] == 4 else np.ones(len(line), np.float32)
    rng = np.random.default_rng(seed)
    view = img.transpose(1, 0, 2) if vertical else img           # from here on every bar runs along the second axis
    see = None if mask is None else (mask.T if vertical else mask)
    u0, v0 = (int(origin[1]), int(origin[0])) if vertical else (int(origin[0]), int(origin[1]))
    way, back, g = abs(int(stop) - u0), stop < u0, np.asarray(ground, np.float32)
    i = 0
    while i < len(line):
        w = int(rng.integers(widths[0], widths[1] + 1))
        drawn, n, left = rng.random() < density, int(round(way * rng.uniform(*lengths))), rng.uniform(*fade)
        rows = np.arange(i, min(i + w, len(line)))
        v = rows + v0
        inside = (v >= 0) & (v < view.shape[0])
        ua, ub = (u0 - n, u0) if back else (u0, u0 + n)
        ca, cb = max(0, ua), min(view.shape[1], ub)
        if drawn and inside.any() and cb > ca:
            src = np.full(len(rows), rows[len(rows) // 2]) if one_colour else rows
            k = np.linspace(1, left, n, dtype=np.float32)
            k = (k[::-1] if back else k)[ca - ua:cb - ua]
            c, a = line[src[inside], :3], al[src[inside]][:, None]
            if see is not None:
                a = a * see[v[inside], ca:cb]
            s = view[v[inside], ca:cb].astype(np.float32)
            view[v[inside], ca:cb] = np.clip(s + (g + (c[:, None] - g) * k[None, :, None] - s) * a[..., None] + 0.5, 0, 255).astype(np.uint8)
        i += w + int(rng.integers(gaps[0], gaps[1] + 1))
    return img


def step_repeat(img, copies, lead, first, ratio=1.35, angle=0.0, mask=None):
    """Copies of one piece left behind it on one straight line, the gaps growing with the distance. The real piece is not drawn here.
    copies: (h,w,4) arrays, nearest first, each already printed its own way (outline, dots, lines, one flat tone ...).
    lead: centre of the real piece. first: gap to the nearest copy, every next gap is `ratio` times longer.
    angle: the way it travels, 0 = to the right, 9 = to the right and slightly up. The farthest copy goes down first. Returns the centres."""
    t, d, centres = np.deg2rad(angle), 0.0, []
    for i in range(len(copies)):
        d += first * ratio ** i
        centres.append((lead[0] - d * np.cos(t), lead[1] + d * np.sin(t)))
    for piece, c in list(zip(copies, centres))[::-1]:
        over(img, place(piece, c, img.shape[:2]), mask)
    return centres
