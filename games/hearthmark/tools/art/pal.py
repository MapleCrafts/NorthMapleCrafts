"""Shared colour and pixel helpers for Hearthmark's art.

All art is drawn at native size (16 px per map tile) on PIL RGBA images.
Colours come in *ramps*: lists of shades from darkest to lightest. Shadows
lean toward cool purple-blue and highlights toward warm yellow, which is what
keeps hand-painted pixel art from looking muddy.

`selout()` draws the outline last: each outline pixel takes a darkened copy of
the colour it touches (a "selective outline"), so a red coat gets a deep red
edge instead of a flat black one.
"""
from PIL import Image
import colorsys, random

def hexc(h, a=255):
    h = h.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), a)

def mix(a, b, t):
    return tuple(int(round(a[i] + (b[i] - a[i]) * t)) for i in range(3)) + (255,)

def hsv(c):
    return colorsys.rgb_to_hsv(c[0] / 255, c[1] / 255, c[2] / 255)

def from_hsv(h, s, v):
    r, g, b = colorsys.hsv_to_rgb(h % 1.0, max(0, min(1, s)), max(0, min(1, v)))
    return (int(round(r * 255)), int(round(g * 255)), int(round(b * 255)), 255)

def shift(c, steps):
    """One step darker (negative) or lighter (positive) with hue shifting.
    Darker = hue toward blue/purple, more saturated; lighter = toward yellow, less saturated."""
    h, s, v = hsv(c)
    for _ in range(abs(steps)):
        if steps < 0:
            # rotate hue toward 0.7 (blue-violet)
            target = 0.72
            d = ((target - h + 0.5) % 1.0) - 0.5
            h = h + d * 0.08
            s = min(1, s * 1.08 + 0.03)
            v = v * 0.8
        else:
            target = 0.13  # warm yellow
            d = ((target - h + 0.5) % 1.0) - 0.5
            h = h + d * 0.07
            s = s * 0.88
            v = min(1, v * 1.12 + 0.04)
    return from_hsv(h, s, v)

def ramp(base, dark=2, light=2):
    """[darkest ... base ... lightest]; base sits at index `dark`."""
    base = hexc(base) if isinstance(base, str) else base
    return [shift(base, -i) for i in range(dark, 0, -1)] + [base] + [shift(base, i) for i in range(1, light + 1)]

def new(w, h):
    return Image.new("RGBA", (w, h), (0, 0, 0, 0))

def put(im, x, y, c):
    if c is not None and 0 <= x < im.width and 0 <= y < im.height:
        im.putpixel((int(x), int(y)), c)

def get(im, x, y):
    if 0 <= x < im.width and 0 <= y < im.height:
        return im.getpixel((int(x), int(y)))
    return (0, 0, 0, 0)

def rect(im, x, y, w, h, c):
    for yy in range(y, y + h):
        for xx in range(x, x + w):
            put(im, xx, yy, c)

def ellipse(im, cx, cy, rx, ry, c, fn=None):
    """Filled ellipse. fn(x, y, nx, ny) -> colour lets callers shade by position (nx, ny in -1..1)."""
    for yy in range(int(cy - ry - 1), int(cy + ry + 2)):
        for xx in range(int(cx - rx - 1), int(cx + rx + 2)):
            nx = (xx + 0.5 - cx) / max(rx, 0.01)
            ny = (yy + 0.5 - cy) / max(ry, 0.01)
            if nx * nx + ny * ny <= 1.0:
                put(im, xx, yy, fn(xx, yy, nx, ny) if fn else c)

def line(im, x0, y0, x1, y1, c):
    n = int(max(abs(x1 - x0), abs(y1 - y0))) + 1
    for i in range(n):
        t = i / max(n - 1, 1)
        put(im, round(x0 + (x1 - x0) * t), round(y0 + (y1 - y0) * t), c)

def poly(im, pts, c):
    ys = [p[1] for p in pts]
    for y in range(int(min(ys)), int(max(ys)) + 1):
        yc = y + 0.5
        xs = []
        for i in range(len(pts)):
            (x0, y0), (x1, y1) = pts[i], pts[(i + 1) % len(pts)]
            if (y0 <= yc < y1) or (y1 <= yc < y0):
                xs.append(x0 + (yc - y0) * (x1 - x0) / (y1 - y0))
        xs.sort()
        for i in range(0, len(xs) - 1, 2):
            for x in range(int(round(xs[i])), int(round(xs[i + 1]))):
                put(im, x, y, c)

def paste(dst, src, x, y):
    dst.alpha_composite(src, (int(x), int(y)))

def flip(im):
    return im.transpose(Image.FLIP_LEFT_RIGHT)

def opaque(im, x, y):
    return get(im, x, y)[3] > 0

def selout(im, strength=3, dark=None, sides=(1, 1, 1, 1), corners=False):
    """Adds a 1 px outline around opaque pixels, tinted by the colour inside.
    The outline is drawn into transparent pixels only, so leave a 1 px margin."""
    out = im.copy()
    w, h = im.size
    src = im.load()
    dst = out.load()
    nb = []
    if sides[0]: nb.append((0, 1))    # pixel above an opaque one
    if sides[1]: nb.append((0, -1))
    if sides[2]: nb.append((1, 0))
    if sides[3]: nb.append((-1, 0))
    if corners:
        nb += [(1, 1), (-1, 1), (1, -1), (-1, -1)]
    for y in range(h):
        for x in range(w):
            if src[x, y][3] != 0:
                continue
            best = None
            for dx, dy in nb:
                xx, yy = x + dx, y + dy
                if 0 <= xx < w and 0 <= yy < h and src[xx, yy][3] > 200:
                    c = src[xx, yy]
                    if best is None or sum(c[:3]) < sum(best[:3]):
                        best = c
            if best is not None:
                o = dark if dark else shift(best, -strength)
                # never lighter than a deep outline
                o = mix(o, (28, 20, 32, 255), 0.55)
                dst[x, y] = o
    return out

def strip(frames):
    w = sum(f.width for f in frames)
    h = max(f.height for f in frames)
    im = new(w, h)
    x = 0
    for f in frames:
        im.alpha_composite(f, (x, h - f.height))
        x += f.width
    return im

def grid(rows):
    """rows: list of lists of equal-size frames -> one sheet."""
    fw, fh = rows[0][0].size
    im = new(fw * max(len(r) for r in rows), fh * len(rows))
    for j, r in enumerate(rows):
        for i, f in enumerate(r):
            im.alpha_composite(f, (i * fw, j * fh))
    return im

def preview(im, scale=6, bg=(70, 90, 70, 255)):
    """Big copy on a flat background, for looking at while drawing."""
    b = Image.new("RGBA", im.size, bg)
    b.alpha_composite(im)
    return b.resize((im.width * scale, im.height * scale), Image.NEAREST)

class Rng(random.Random):
    pass
