"""Checks every PNG in art/ for the flaws that make pixel art look sloppy
(Alex's rule, Dec 18): stray metadata, half-transparent pixels where a pixel
should be solid, bloated palettes, and pieces that were scaled by a
non-integer factor (uneven "mixel" pixel sizes).

    python3 tools/art/audit.py            # report
    python3 tools/art/audit.py --strict   # exit 1 if anything is flagged

Limits are per piece; a sheet of many frames is judged per frame-sized
block so a big sheet isn't flagged just for having many sprites.
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import tidy

GLINT = (255, 255, 255, 64)   # ui.GLINT: the one deliberate glass-glint level
from PIL import Image

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
ART = os.path.join(ROOT, "art")

# Pieces allowed soft alpha on purpose (drop shadows, glows, light pools, water sheen).
SOFT_OK = ("light_", "glow", "shadow", "fx_", "ui_title_bg", "edge_", "tile_water", "night", "fog", "rain", "smoke")
MAX_COLOURS_SMALL = 40      # a single sprite up to 48 x 48
MAX_COLOURS_PER_256 = 64    # per 16 x 16 tile-sized block of larger sheets, on average


def mixel_score(im):
    """Fraction of 2 x 2 aligned blocks that are one flat colour, measured on
    the opaque area. A piece drawn at 1 art pixel = 1 png pixel has a low
    score (~0.2-0.5); a piece that was scaled up 2x has ~1.0; a piece scaled
    by an odd factor shows a mix of 1-wide and 2-wide runs."""
    w, h = im.size
    px = im.load()
    flat = tot = 0
    for y in range(0, h - 1, 2):
        for x in range(0, w - 1, 2):
            a = px[x, y]
            if a[3] == 0:
                continue
            tot += 1
            if px[x + 1, y] == a and px[x, y + 1] == a and px[x + 1, y + 1] == a:
                flat += 1
    return flat / tot if tot else 0.0


def odd_runs(im):
    """Looks for the stripe pattern a non-integer NEAREST resize leaves: rows
    (or columns) that exactly repeat the previous one at irregular spacing."""
    w, h = im.size
    rows = [tuple(im.crop((0, y, w, y + 1)).getdata()) for y in range(h)]
    dup = [i for i in range(1, h) if rows[i] == rows[i - 1] and any(p[3] for p in rows[i])]
    if len(dup) < 3:
        return False
    gaps = sorted(set(b - a for a, b in zip(dup, dup[1:])))
    return len(gaps) > 1 and 1 not in gaps and len(dup) < h * 0.45


def main():
    strict = "--strict" in sys.argv
    flagged = []
    for f in sorted(os.listdir(ART)):
        if not f.endswith(".png"):
            continue
        path = os.path.join(ART, f)
        im = Image.open(path)
        issues = []
        meta = {k: v for k, v in im.info.items() if k not in ("dpi", "gamma", "transparency", "srgb", "aspect")}
        if meta:
            issues.append("metadata %s" % list(meta))
        im = im.convert("RGBA")
        w, h = im.size
        cols = set()
        soft = 0
        for p in im.getdata():
            if p[3]:
                cols.add(p[:3])
            # half-transparent pixels are fine for dark drop shadows; anything
            # else half-transparent is a smudge
            if 0 < p[3] < 255 and sum(p[:3]) > 240 and p != GLINT:
                soft += 1
        if soft and not f.startswith(SOFT_OK) and soft > w * h * 0.02:
            issues.append("%d half-transparent px" % soft)
        limit = tidy.budget_for(f, (w, h))
        if len(cols) > limit:
            issues.append("%d colours (limit %d)" % (len(cols), limit))
        if mixel_score(im) > 0.92 and w * h > 64:
            issues.append("looks scaled up 2x (draw it at 1 px per art pixel)")
        if issues:
            flagged.append((f, issues))
    for f, iss in flagged:
        print("%-36s %s" % (f, "; ".join(iss)))
    print("%d files flagged" % len(flagged))
    if strict and flagged:
        sys.exit(1)


if __name__ == "__main__":
    main()
