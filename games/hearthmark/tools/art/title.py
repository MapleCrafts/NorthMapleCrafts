"""The title screen: a dusk view of the crossroads town (ui_title_bg, 320 x 180,
drawn 4x to fill a 1280 x 720 screen) and the Hearthmark logo (ui_logo).
hud.gd draw_logo() draws both, plus drifting fireflies and window flicker.
Preview: python3 title.py -> /tmp/title_x4.png
"""
from pal import *
from PIL import Image, ImageDraw, ImageFont
import math
import os
import random

W, H = 320, 180
HERE = os.path.dirname(os.path.abspath(__file__))
FONT = os.path.join(HERE, "..", "..", "fonts", "PixelifySans-SemiBold.ttf")

SKY = [hexc(h) for h in ("1a1438", "241a4a", "34205a", "4a2a66", "6a3470", "8c406e", "b0506a", "d06a62", "e88a5c", "f4ae62", "fad07a")]
HILL_FAR = [hexc(h) for h in ("4a2e62", "56346a", "623a70")]
HILL_MID = [hexc(h) for h in ("2e2048", "382652", "42305c")]
NEAR = [hexc(h) for h in ("140e22", "1c1430", "24193a", "2e2046")]
WIN = [hexc(h) for h in ("c86a2a", "f0a040", "fcd870", "fff4c0")]
ROOF = [hexc(h) for h in ("1c1428", "261a34", "302240")]

def bayer(x, y):
    m = ((0, 8, 2, 10), (12, 4, 14, 6), (3, 11, 1, 9), (15, 7, 13, 5))
    return m[y % 4][x % 4] / 16.0

def sky(im):
    horizon = 118
    for y in range(H):
        t = min(1.0, max(0.0, y / horizon))
        f = t ** 1.35 * (len(SKY) - 1)
        i = int(f)
        frac = f - i
        for x in range(W):
            j = i + (1 if frac > bayer(x, y) and i + 1 < len(SKY) else 0)
            put(im, x, y, SKY[j])
    rnd = random.Random(3)
    for _ in range(90):
        x, y = rnd.randrange(W), rnd.randrange(0, 70)
        b = rnd.random()
        c = (255, 250, 230, 255) if b > 0.85 else (220, 210, 240, 255) if b > 0.5 else (150, 140, 190, 255)
        put(im, x, y, c)
        if b > 0.93:
            for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                put(im, x + dx, y + dy, (170, 160, 210, 255))
    # a big low moon behind the hills, haloed
    mx, my, mr = 292, 66, 11
    for y in range(my - mr - 8, my + mr + 9):
        for x in range(mx - mr - 8, mx + mr + 9):
            d = math.hypot(x - mx, y - my)
            if d <= mr:
                shade = 0 if (x - mx) + (y - my) * 0.4 < 6 else 1
                c = (252, 240, 214, 255) if shade == 0 else (232, 214, 190, 255)
                if (x * 7 + y * 3) % 23 == 0 and d < mr - 2:
                    c = (226, 206, 184, 255)
                put(im, x, y, c)
            elif d <= mr + 2:
                put(im, x, y, mix(get(im, x, y), (250, 220, 200, 255), 0.30))   # a soft halo in two solid steps
            elif d <= mr + 5:
                put(im, x, y, mix(get(im, x, y), (250, 220, 200, 255), 0.14))

def ridge(im, base, amp, freq, phase, ramp_, seed):
    rnd = random.Random(seed)
    offs = [rnd.uniform(0, 6.28) for _ in range(3)]
    for x in range(W):
        h = base - amp * (0.55 * math.sin(x * freq + phase + offs[0]) + 0.3 * math.sin(x * freq * 2.3 + offs[1]) + 0.15 * math.sin(x * freq * 5.1 + offs[2]))
        for y in range(int(h), H):
            c = ramp_[2] if y < h + 2 else ramp_[1] if y < h + 10 else ramp_[0]
            put(im, x, y, c)

def pine(im, x, base, h, col, lit=None):
    for k in range(h):
        y = base - k
        half = (h - k) * 0.32 + (0.8 if k % 3 == 0 else 0)
        for xx in range(int(x - half), int(x + half) + 1):
            put(im, xx, y, col)
        if lit and k % 3 == 1:
            put(im, int(x - half), y, lit)
    put(im, x, base - h, col)

def house(im, x, base, w, h, roof_h, lights, rnd, chimney=True, steep=1.0):
    """A silhouetted house: dark walls, a darker gable roof, warm windows."""
    for y in range(base - h, base):
        for xx in range(x, x + w):
            put(im, xx, y, NEAR[2] if xx > x else NEAR[3])
    cx = x + w / 2
    for k in range(roof_h):
        y = base - h - k
        half = (w / 2 + 1) - k * (w / 2 + 1) / roof_h * steep
        for xx in range(int(cx - half), int(cx + half) + 1):
            put(im, xx, y, ROOF[1] if xx < cx else ROOF[0])
        put(im, int(cx - half), y, ROOF[2])
    if chimney:
        chx = x + w - 3
        for y in range(base - h - roof_h + 1, base - h - roof_h // 3):
            put(im, chx, y, NEAR[1]); put(im, chx + 1, y, NEAR[1])
    for (wx, wy) in lights:
        put(im, x + wx, base - wy, WIN[2]); put(im, x + wx + 1, base - wy, WIN[1])
        put(im, x + wx, base - wy + 1, WIN[1]); put(im, x + wx + 1, base - wy + 1, WIN[0])

def store(im, x, base):
    """The general store, centre stage: two storeys, a porch, a lit sign board."""
    w, h = 34, 22
    for y in range(base - h, base):
        for xx in range(x, x + w):
            put(im, xx, y, NEAR[2] if (xx - x) % 4 else NEAR[1])
    cx = x + w / 2
    for k in range(13):
        y = base - h - k
        half = w / 2 + 2 - k * (w / 2 + 2) / 13
        for xx in range(int(cx - half), int(cx + half) + 1):
            put(im, xx, y, ROOF[1] if xx < cx else ROOF[0])
    # false-front sign board with warm light spilling on it
    for y in range(base - h - 5, base - h + 1):
        for xx in range(x + 7, x + w - 7):
            put(im, xx, y, hexc("5a3a2a") if y > base - h - 5 else hexc("7a5034"))
    for xx in range(x + 9, x + w - 9, 2):
        put(im, xx, base - h - 2, WIN[2])
    # upstairs windows
    for wx in (6, 15, 24):
        for yy in range(base - h + 3, base - h + 7):
            put(im, x + wx, yy, WIN[2]); put(im, x + wx + 1, yy, WIN[1]); put(im, x + wx + 2, yy, WIN[1])
    # big shop windows and a lit door under a porch roof
    for yy in range(base - 9, base - 1):
        for xx in list(range(x + 3, x + 12)) + list(range(x + 22, x + 31)):
            put(im, xx, yy, WIN[2] if yy < base - 6 else WIN[1])
        for xx in range(x + 15, x + 19):
            put(im, xx, yy, WIN[3] if yy < base - 5 else WIN[2])
    for xx in range(x - 1, x + w + 1):
        put(im, xx, base - 11, NEAR[3]); put(im, xx, base - 10, NEAR[0])
    for px in (x, x + 13, x + 20, x + w - 1):
        for yy in range(base - 10, base):
            put(im, px, yy, NEAR[0])

def glow(im, cx, cy, r, col, strength=0.4):
    for y in range(int(cy - r), int(cy + r) + 1):
        for x in range(int(cx - r), int(cx + r) + 1):
            d = math.hypot(x - cx, y - cy) / r
            if d < 1 and 0 <= x < W and 0 <= y < H:
                a = (1 - d) ** 2 * strength
                if bayer(x, y) < a * 2.2:
                    put(im, x, y, mix(get(im, x, y), col, min(0.6, a * 1.4)))

def title_bg():
    im = new(W, H)
    sky(im)
    ridge(im, 112, 14, 0.018, 0.4, HILL_FAR, 1)
    ridge(im, 124, 9, 0.031, 2.0, HILL_MID, 2)
    rnd = random.Random(7)
    # tree line behind the town
    for x in range(0, W, 5):
        pine(im, x + rnd.randint(-1, 1), 134, rnd.randint(10, 18), NEAR[1], NEAR[2])
    # ground
    for y in range(132, H):
        for x in range(W):
            put(im, x, y, NEAR[1] if y < 140 else NEAR[0])
    # the town: houses either side of the store
    house(im, 40, 140, 22, 13, 9, [(4, 8), (15, 8)], rnd)
    house(im, 68, 140, 18, 11, 8, [(6, 7)], rnd, chimney=False)
    house(im, 196, 140, 20, 12, 9, [(5, 8), (13, 8)], rnd)
    house(im, 222, 140, 26, 15, 11, [(5, 10), (18, 10), (11, 5)], rnd)
    house(im, 258, 140, 16, 10, 7, [(5, 6)], rnd, chimney=False)
    # a barn far left and the Pact Stone silhouette by the road
    house(im, 6, 140, 24, 14, 10, [], rnd, chimney=False, steep=0.8)
    store(im, 143, 140)
    for y in range(124, 140):
        put(im, 120, y, NEAR[2]); put(im, 121, y, NEAR[2])
        if y < 127:
            put(im, 122, y, NEAR[2])
    put(im, 121, 123, NEAR[2])
    # the road coming toward us from the store, in perspective
    for y in range(140, H):
        t = (y - 140) / (H - 140)
        half = 8 + t * 62
        for x in range(int(160 - half), int(160 + half) + 1):
            c = hexc("3a2c3a")
            off = abs(x - 160) / max(half, 1)
            if 0.38 < off < 0.5:
                c = hexc("30242f")          # the wheel ruts, converging on the store
            elif off < 0.12:
                c = hexc("443444")          # the worn crown of the road
            if abs(x - 160) > half - 2:
                c = NEAR[0]
            put(im, x, y, c)
    # warm light from the store on the road
    glow(im, 160, 140, 34, hexc("f0a050"), 0.45)
    # street lamps along the road
    for (lx, ly, lh) in ((132, 150, 14), (188, 150, 14), (110, 168, 20), (210, 168, 20)):
        for y in range(ly - lh, ly):
            put(im, lx, y, NEAR[0])
        for dx in range(-1, 2):
            put(im, lx + dx, ly - lh - 1, WIN[2]); put(im, lx + dx, ly - lh - 2, WIN[3] if dx == 0 else WIN[1])
        glow(im, lx, ly - lh - 1, 10, hexc("f8c060"), 0.5)
    # foreground grass silhouettes with a few lit blades
    for x in range(W):
        if abs(x - 160) < 70 + (x % 3):
            continue
        hgt = 4 + int(3 * math.sin(x * 0.7) + 2 * math.sin(x * 1.9))
        for k in range(max(1, hgt)):
            put(im, x, H - 1 - k, NEAR[0])
    return im

def logo():
    """HEARTHMARK in gold with a dark outline and drop shadow, a small lantern
    between the words' halves on top, and a ribbon tagline under it."""
    size = 34
    font = ImageFont.truetype(FONT, size)
    text = "Hearthmark"
    bbox = font.getbbox(text)
    tw, th = bbox[2] - bbox[0], bbox[3] - bbox[1]
    pad = 6
    w, h = tw + pad * 2, th + pad * 2 + 14
    mask = Image.new("L", (w, h), 0)
    ImageDraw.Draw(mask).text((pad - bbox[0], pad + 12 - bbox[1]), text, font=font, fill=255)
    m = mask.load()
    im = new(w, h)
    top, bot = pad + 12, pad + 12 + th
    GOLD = [hexc(h) for h in ("7a3e18", "a85a20", "d08830", "eab048", "f8d470", "fff0b0")]
    def on(x, y):
        return 0 <= x < w and 0 <= y < h and m[x, y] > 127
    # drop shadow (2 px down) and outline
    for y in range(h):
        for x in range(w):
            if on(x, y - 2) or on(x - 1, y - 2) or on(x + 1, y - 2):
                put(im, x, y, (24, 12, 20, 200))
    for y in range(h):
        for x in range(w):
            if not on(x, y) and any(on(x + dx, y + dy) for dx in (-1, 0, 1) for dy in (-1, 0, 1)):
                put(im, x, y, hexc("2a1410"))
    for y in range(h):
        for x in range(w):
            if on(x, y):
                t = (y - top) / max(1, th)
                i = 5 if t < 0.18 else 4 if t < 0.45 else 3 if t < 0.7 else 2
                if not on(x, y - 1):
                    i = 5
                if not on(x, y + 1):
                    i = 1
                put(im, x, y, GOLD[i])
    # a small hanging lantern over the middle of the word
    cx = w // 2
    for y in range(0, 4):
        put(im, cx, y, hexc("3a2a2a"))
    for (x, y, c) in ((cx - 2, 4, "6a4420"), (cx - 1, 4, "c89a3a"), (cx, 4, "e8c05a"), (cx + 1, 4, "9a6a2a"), (cx + 2, 4, "6a4420")):
        put(im, x, y, hexc(c))
    for y in range(5, 10):
        put(im, cx - 2, y, hexc("2a1e24")); put(im, cx + 2, y, hexc("2a1e24"))
        for x in range(cx - 1, cx + 2):
            put(im, x, y, hexc("fff0b0") if y in (7, 8) and x == cx else hexc("f8c060") if y > 5 else hexc("f0a040"))
    for x in range(cx - 2, cx + 3):
        put(im, x, 10, hexc("6a4420"))
    return selout(im)

if __name__ == "__main__":
    bg = title_bg().resize((W * 4, H * 4), Image.NEAREST)
    lg = logo()
    lg = lg.resize((lg.width * 4, lg.height * 4), Image.NEAREST)
    bg.alpha_composite(lg, ((W * 4 - lg.width) // 2, 40))
    bg.save("/tmp/title_x4.png")
