"""Tiny pixel-art helpers for the stand-in art generator.

Everything works on PIL RGBA images at native pixel size (16 px per tile).
Shapes are drawn flat, then `shade()` adds a light rim (top-left) and a dark
rim (bottom-right), and `outline()` adds a dark outline tinted by the colour
next to it. That gives the soft, readable look of hand-made pixel art.
"""
from PIL import Image
import random

def hexc(h, a=255):
    h = h.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), a)

def mix(c1, c2, t):
    return tuple(int(round(c1[i] + (c2[i] - c1[i]) * t)) for i in range(3)) + (c1[3] if len(c1) > 3 else 255,)

def dark(c, t=0.25):
    # shift shadows a little toward purple-blue, like painted pixel art
    return mix(c, (40, 30, 60, 255), t)

def light(c, t=0.25):
    return mix(c, (255, 248, 220, 255), t)

def new(w, h):
    return Image.new("RGBA", (w, h), (0, 0, 0, 0))

def px(im, x, y, c):
    if 0 <= x < im.width and 0 <= y < im.height and c is not None:
        im.putpixel((int(x), int(y)), c)

def get(im, x, y):
    if 0 <= x < im.width and 0 <= y < im.height:
        return im.getpixel((x, y))
    return (0, 0, 0, 0)

def rect(im, x, y, w, h, c):
    for yy in range(y, y + h):
        for xx in range(x, x + w):
            px(im, xx, yy, c)

def ellipse(im, cx, cy, rx, ry, c):
    for yy in range(int(cy - ry - 1), int(cy + ry + 2)):
        for xx in range(int(cx - rx - 1), int(cx + rx + 2)):
            dx = (xx + 0.5 - cx) / max(rx, 0.01)
            dy = (yy + 0.5 - cy) / max(ry, 0.01)
            if dx * dx + dy * dy <= 1.0:
                px(im, xx, yy, c)

def line(im, x0, y0, x1, y1, c):
    n = int(max(abs(x1 - x0), abs(y1 - y0))) + 1
    for i in range(n):
        t = i / max(n - 1, 1)
        px(im, round(x0 + (x1 - x0) * t), round(y0 + (y1 - y0) * t), c)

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
                px(im, x, y, c)

def template(im, rows, pal, ox=0, oy=0, flip=False):
    """Draws an ASCII template. Each character is a key in pal ('.' = skip)."""
    w = max(len(r) for r in rows)
    for y, r in enumerate(rows):
        for x, ch in enumerate(r):
            if ch in pal and pal[ch] is not None:
                xx = (w - 1 - x) if flip else x
                px(im, ox + xx, oy + y, pal[ch])

def shade(im, region=None, hi=0.22, lo=0.28):
    """Light rim on top/left edges, dark rim on bottom/right edges of each colour area."""
    src = im.copy()
    W, H = im.size
    for y in range(H):
        for x in range(W):
            c = src.getpixel((x, y))
            if c[3] == 0:
                continue
            if region and not region(x, y):
                continue
            up = src.getpixel((x, y - 1)) if y > 0 else (0, 0, 0, 0)
            lf = src.getpixel((x - 1, y)) if x > 0 else (0, 0, 0, 0)
            dn = src.getpixel((x, y + 1)) if y < H - 1 else (0, 0, 0, 0)
            rt = src.getpixel((x + 1, y)) if x < W - 1 else (0, 0, 0, 0)
            if dn[3] == 0 or rt[3] == 0:
                im.putpixel((x, y), dark(c, lo))
            elif up[3] == 0 or lf[3] == 0:
                im.putpixel((x, y), light(c, hi))

def outline(im, col=None, strength=0.62):
    """Adds a 1 px outline around opaque pixels, tinted by the neighbour."""
    src = im.copy()
    W, H = im.size
    for y in range(H):
        for x in range(W):
            if src.getpixel((x, y))[3] != 0:
                continue
            for dx, dy in ((0, 1), (0, -1), (1, 0), (-1, 0)):
                n = get(src, x + dx, y + dy)
                if n[3] != 0:
                    im.putpixel((x, y), col if col else mix(n, (28, 18, 26, 255), strength))
                    break

def noise_fill(im, x, y, w, h, base, rng, spread=0.08, specks=None):
    """Fills a rect with subtly varied pixels (for ground tiles)."""
    for yy in range(y, y + h):
        for xx in range(x, x + w):
            r = rng.random()
            c = base
            if r < 0.18:
                c = dark(base, spread)
            elif r > 0.86:
                c = light(base, spread)
            px(im, xx, yy, c)
    if specks:
        for (col, n) in specks:
            for _ in range(n):
                px(im, x + rng.randrange(w), y + rng.randrange(h), col)

def scale(im, k):
    return im.resize((im.width * k, im.height * k), Image.NEAREST)

def strip(frames):
    w = sum(f.width for f in frames)
    h = max(f.height for f in frames)
    out = new(w, h)
    x = 0
    for f in frames:
        out.paste(f, (x, h - f.height), f)
        x += f.width
    return out

def sheet(grid):
    """grid: list of rows of frames (all same size)."""
    fw, fh = grid[0][0].size
    out = new(fw * len(grid[0]), fh * len(grid))
    for r, row in enumerate(grid):
        for c, f in enumerate(row):
            out.paste(f, (c * fw, r * fh), f)
    return out
