"""Palette tidying for every saved piece (Dec 18, Alex's 'no AI tells' rule).

Hand-made pixel art uses a small, deliberate set of colours per sprite. Our
generators shade with mix(), which can leave many near-identical colours
that nobody would pick on purpose. Before saving, each piece:
  1. merges colours that are almost the same (a change you can't see), then
  2. if it still has more than its budget, reduces to the budget with a
     median-cut palette and NO dithering (no noise is added).
Alpha is kept as drawn; half-transparent pixels are only allowed for soft
shadows and glows.
"""
from PIL import Image

NEAR = 7          # colours closer than this (max channel difference) are merged


def colours(im):
    return {p[:3] for p in im.getdata() if p[3]}


def merge_near(im, near=NEAR):
    """Snap each colour to the most-used colour within `near` of it."""
    counts = {}
    for p in im.getdata():
        if p[3]:
            counts[p[:3]] = counts.get(p[:3], 0) + 1
    keep = []
    remap = {}
    for c, _ in sorted(counts.items(), key=lambda kv: -kv[1]):
        for k in keep:
            if max(abs(c[0] - k[0]), abs(c[1] - k[1]), abs(c[2] - k[2])) <= near:
                remap[c] = k
                break
        else:
            keep.append(c)
            remap[c] = c
    out = im.copy()
    px = out.load()
    w, h = out.size
    for y in range(h):
        for x in range(w):
            p = px[x, y]
            if p[3]:
                q = remap[p[:3]]
                px[x, y] = (q[0], q[1], q[2], p[3])
    return out


def cap(im, budget):
    cols = colours(im)
    if len(cols) <= budget:
        return im
    w, h = im.size
    rgb = Image.new("RGB", (w, h))
    rgb.putdata([p[:3] for p in im.getdata()])
    # palette from opaque pixels only
    ops = [p[:3] for p in im.getdata() if p[3]]
    sample = Image.new("RGB", (len(ops), 1))
    sample.putdata(ops)
    pal = sample.quantize(colors=budget, method=Image.Quantize.MEDIANCUT, dither=Image.Dither.NONE)
    q = rgb.quantize(palette=pal, dither=Image.Dither.NONE).convert("RGB")
    out = im.copy()
    px, qp = out.load(), q.load()
    for y in range(h):
        for x in range(w):
            a = px[x, y][3]
            if a:
                c = qp[x, y]
                px[x, y] = (c[0], c[1], c[2], a)
    return out


def budget_for(name, size):
    w, h = size
    if name.startswith(("building_",)):
        return 64
    if name.startswith(("ui_title_bg", "tile_", "edge_")):
        return 96
    if name.startswith(("portrait_",)):
        return 9999     # approved by Alex as they are: only near-duplicates are merged
    if name.startswith(("npc_", "player_", "customer")):
        return 9999     # same: the models are approved
    return 32


def tidy(name, im):
    im = im.convert("RGBA")
    im = merge_near(im)
    return cap(im, budget_for(name, im.size))
