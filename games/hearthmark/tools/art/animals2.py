"""Hearthmark farm animals, second pass (Dec 17).

Two style takes for Alex to pick from:
  take "soft"  - realistic proportions, smooth light from the upper left, hue-shifted shading
  take "cute"  - rounder, bigger heads, chunkier outline, flatter 3-tone shading
Each animal is drawn facing right; the game flips it for left. Walk = 4 frames.
Preview: python3 animals2.py  -> /tmp/animals2.png
"""
import math
from pal import *

LIGHT = (-0.5, -0.6, 0.62)


def lam(nx, ny):
    d = nx * nx + ny * ny
    nz = math.sqrt(max(0.0, 1 - d))
    return nx * LIGHT[0] + ny * LIGHT[1] + nz * LIGHT[2]


def blob(im, cx, cy, rx, ry, rmp, flat=False, pattern=None):
    """A shaded ellipse. rmp = ramp list (dark..light), base at index 2."""
    for y in range(int(cy - ry) - 1, int(cy + ry) + 2):
        for x in range(int(cx - rx) - 1, int(cx + rx) + 2):
            nx, ny = (x + 0.5 - cx) / rx, (y + 0.5 - cy) / ry
            if nx * nx + ny * ny > 1.0:
                continue
            l = lam(nx, ny)
            if flat:
                i = 3 if l > 0.7 else 2 if l > 0.25 else 1
            else:
                i = 4 if l > 0.88 else 3 if l > 0.66 else 2 if l > 0.35 else 1 if l > 0.1 else 0
            c = rmp[i]
            if pattern:
                c = pattern(x, y, i) or c
            put(im, x, y, c)


def leg(im, x, y0, y1, rmp, w=2, hoof=None):
    for y in range(y0, y1 + 1):
        for k in range(w):
            put(im, x + k, y, rmp[1] if k == w - 1 else rmp[2])
    if hoof:
        for k in range(w):
            put(im, x + k, y1, hoof)


# walk: (front-near, front-far, back-near, back-far) leg offsets in x, and body bob
WALK = [((1, -1, -1, 1), 0), ((0, 0, 0, 0), -1), ((-1, 1, 1, -1), 0), ((0, 0, 0, 0), -1)]


def cow(frame=0, take="soft"):
    cute = take == "cute"
    graze = frame >= 4
    W, H = (40, 30)
    im = new(W, H)
    white = ramp("ece6da", 2, 2)
    black = ramp("2a2228", 2, 2)
    pink = ramp("e8a0a0", 2, 2)
    hoof = hexc("2a2026")
    offs, bob = WALK[frame % 4] if not graze else ((0, 0, 0, 0), 0)
    by = 14 + bob
    if cute:
        bx, brx, bry = 18, 11, 8
    else:
        bx, brx, bry = 18, 12.5, 7
    legy0, legy1 = by + 3, 27
    # far legs first (darker)
    dark_white = [shift(c, -1) for c in white]
    leg(im, bx - 8 + offs[3], legy0, legy1, dark_white, 3, hoof)
    leg(im, bx + 6 + offs[1], legy0, legy1, dark_white, 3, hoof)
    # tail
    for k in range(7):
        put(im, bx - brx + 0 - (k // 4), by - 3 + k, white[1])
    put(im, bx - brx - 2, by + 4, black[2]); put(im, bx - brx - 1, by + 4, black[2]); put(im, bx - brx - 2, by + 5, black[1])
    # body with black patches
    rng = Rng(7)
    spots = [(bx - 5, by - 2, 4.5, 3.5), (bx + 5, by + 1, 3.5, 3), (bx - 9, by + 3, 2.5, 2.5)]

    def patt(x, y, i):
        for sx, sy, rx, ry in spots:
            if ((x + 0.5 - sx) / rx) ** 2 + ((y + 0.5 - sy) / ry) ** 2 <= 1.0:
                return black[min(4, i + 0 if not cute else i)]
        return None
    blob(im, bx, by, brx, bry, white, flat=cute, pattern=patt)
    # udder
    blob(im, bx + 4, by + bry - 1, 3, 2, pink, flat=True)
    # near legs
    leg(im, bx - 8 + offs[2], legy0 + 1, legy1, white, 3, hoof)
    leg(im, bx + 6 + offs[0], legy0 + 1, legy1, white, 3, hoof)
    # head
    hx, hy = (bx + brx + 3, by - 4) if not cute else (bx + brx + 2, by - 5)
    if graze:
        hx, hy = bx + brx + 2, by + 7 + (frame - 4)          # head down to the grass, chewing
        for k in range(5):                                    # the neck reaching down
            blob(im, bx + brx - 1 + k * 0.6, by + k * 1.4, 3.5, 3.5, white)
    hrx, hry = (4.5, 5) if not cute else (6, 6)
    blob(im, hx, hy, hrx, hry, white, flat=cute,
         pattern=lambda x, y, i: black[i] if (x < hx - 1 and y < hy - 1) else None)
    blob(im, hx + (3 if not cute else 3), hy + (3 if not cute else 3), 3.2 if not cute else 3.8, 2.4 if not cute else 2.8, pink, flat=cute)
    put(im, int(hx + 4), int(hy + 3), pink[0])                 # nostril
    put(im, int(hx + 1), int(hy - 1), black[0])                # eye
    if cute:
        put(im, int(hx + 1), int(hy - 2), black[0]); put(im, int(hx + 1) + 1, int(hy - 2), (255, 255, 255, 255))
    # ear + horn
    for k in range(3):
        put(im, int(hx - 3 - k), int(hy - 3 + k // 2), black[2] if k < 2 else black[1])
    put(im, int(hx - 1), int(hy - hry), hexc("e8dcb8")); put(im, int(hx - 1), int(hy - hry - 1), hexc("c8b890"))
    out = selout(im, 3 if not cute else 5)
    return out


def sheep(frame=0, take="soft"):
    cute = take == "cute"
    graze = frame >= 4
    W, H = 34, 26
    im = new(W, H)
    wool = ramp("f0ead8", 2, 2)
    face = ramp("3a3036", 2, 2)
    offs, bob = WALK[frame % 4] if not graze else ((0, 0, 0, 0), 0)
    by = 12 + bob
    bx = 15
    legy0, legy1 = by + 4, 23
    for i, (lx, o) in enumerate(((bx - 6, offs[3]), (bx + 5, offs[1]))):
        leg(im, lx + o, legy0, legy1, [shift(c, -1) for c in face], 2)
    # cloud of wool: overlapping puffs with bumpy rim
    puffs = [(bx - 6, by, 5.5), (bx, by - 2, 6.5), (bx + 6, by, 5.5), (bx - 2, by + 3, 6), (bx + 4, by + 3, 5.5)]
    if cute:
        puffs = [(bx - 5, by, 6.5), (bx + 1, by - 2, 7.5), (bx + 6, by + 1, 6), (bx, by + 3, 7)]
    for (px, py, r) in sorted(puffs, key=lambda p: p[1]):
        blob(im, px, py, r, r * 0.85, wool, flat=cute,
             pattern=(None if cute else (lambda x, y, i: wool[max(0, i - 1)] if (x * 3 + y * 5) % 11 == 0 and i < 4 else None)))
    for lx, o in ((bx - 6, offs[2]), (bx + 5, offs[0])):
        leg(im, lx + o, legy0 + 1, legy1, face, 2)
    hx, hy = (bx + 11, by - 2) if not cute else (bx + 11, by - 3)
    if graze:
        hx, hy = bx + 11, by + 7 + (frame - 4)
    blob(im, hx, hy, 3.5 if not cute else 4.5, 4 if not cute else 4.5, face, flat=cute)
    blob(im, hx - 1, hy - 3.5, 3 if not cute else 4, 1.8, wool, flat=True)    # wool tuft on the head
    put(im, hx - 4, hy - 1, face[1]); put(im, hx - 5, hy, face[1])            # ear
    put(im, int(hx + 1), int(hy), (250, 240, 220, 255) if cute else face[4])  # eye glint
    if cute:
        put(im, int(hx + 1), int(hy + 1), (20, 14, 18, 255))
    return selout(im, 3 if not cute else 5)


def chicken(frame=0, take="soft"):
    cute = take == "cute"
    peck = frame >= 4
    W, H = 18, 18
    im = new(W, H)
    white = ramp("f4efe4", 2, 2)
    red = ramp("d03a30", 2, 2)
    yel = ramp("e8b040", 2, 2)
    step = [0, -1, 0, -1][frame % 4] if not peck else 0
    by = 9 + step
    # legs
    for k, lx in enumerate((7, 9)):
        ly = by + 4
        for y in range(ly, 16):
            put(im, lx + ((frame + k) % 2 if y == 15 else 0), y, yel[1])
        put(im, lx + 1, 15, yel[1])
    # tail feathers
    for k in range(4):
        put(im, 3 - k // 2, by - 2 - k, white[1 + (k % 2)])
        put(im, 4 - k // 2, by - 2 - k, white[2])
    blob(im, 8, by + 1, 5.5 if not cute else 5.5, 4 if not cute else 4.5, white, flat=cute)
    # wing
    blob(im, 7, by + 1, 3, 2, [shift(c, -1) for c in white], flat=True)
    hx, hy = (12, by - 3) if not peck else (13, by + 2 + (frame - 4) * 2)
    blob(im, hx, hy, 2.5 if not cute else 3.2, 2.5 if not cute else 3.2, white, flat=cute)
    put(im, hx - 1, hy - 3, red[2]); put(im, hx, hy - 3, red[3]); put(im, hx + 1, hy - 3, red[2]); put(im, hx, hy - 4, red[2])
    put(im, hx + 3, hy, yel[2]); put(im, hx + 4, hy, yel[1]) if cute else put(im, hx + 3, hy + 1, yel[1])
    put(im, hx + 1, hy + 2, red[2])                     # wattle
    put(im, hx + 1, hy - 1, (24, 16, 20, 255))
    return selout(im, 3 if not cute else 5)


COLS = 6   # 4 walk frames, 2 grazing/pecking frames


def sheet(fn):
    return strip([fn(f, "soft") for f in range(COLS)])


ANIMALS = {"cow": cow, "sheep": sheep, "chicken": chicken}


if __name__ == "__main__":
    from PIL import Image
    bg = (106, 150, 82, 255)
    rows = []
    for take in ("soft", "cute"):
        frames = [cow(f, take) for f in range(4)] + [sheep(f, take) for f in range(2)] + [chicken(f, take) for f in range(2)]
        rows.append(frames)
    W = max(sum(f.width + 6 for f in r) for r in rows) + 10
    H = sum(max(f.height for f in r) + 8 for r in rows) + 8
    c = Image.new("RGBA", (W, H), bg)
    y = 6
    for r in rows:
        x = 6
        h = max(f.height for f in r)
        for f in r:
            c.alpha_composite(f, (x, y + h - f.height))
            x += f.width + 6
        y += h + 8
    c.resize((c.width * 6, c.height * 6), Image.NEAREST).save("/tmp/animals2.png")
