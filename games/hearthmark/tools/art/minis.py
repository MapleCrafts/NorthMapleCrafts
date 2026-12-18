"""16 x 16 versions of the 32 x 32 item icons, for goods shown in the world.

The world is drawn at 2x (one art pixel = 2 world units), so a 32 px icon drawn
there would have smaller pixels than everything around it (a mixel). Each 2 x 2
block of the icon becomes one pixel: the colour most of the block uses; on a
tie, the one nearest the block's average (darker wins a near-tie, which keeps
outlines and shading readable)."""
from collections import Counter
from PIL import Image


def mini(im):
    im = im.convert("RGBA")
    w, h = im.size
    out = Image.new("RGBA", (w // 2, h // 2), (0, 0, 0, 0))
    for y in range(h // 2):
        for x in range(w // 2):
            px = [im.getpixel((x * 2 + i, y * 2 + j)) for j in (0, 1) for i in (0, 1)]
            solid = [p for p in px if p[3] > 127]
            if len(solid) < 2:
                continue
            c = Counter(solid).most_common()
            if len(c) > 1 and c[0][1] == c[1][1]:
                avg = [sum(p[i] for p in solid) / len(solid) for i in range(3)]
                tied = [q for q, n in c if n == c[0][1]]
                best = min(tied, key=lambda p: sum((p[i] - avg[i]) ** 2 for i in range(3)) + sum(p[:3]) * 2)
            else:
                best = c[0][0]
            out.putpixel((x, y), best[:3] + (255,))
    return out
