"""Chat portraits: detailed head-and-shoulders pixel art for the talk box.

Each villager (and each player look) gets a 56 x 72 portrait built from the same
look as their sprite in cast.py (skin, eyes, hair style and colour, beard, top,
neckline, jacket, hats, glasses...), so a new villager gets a portrait for free.

Sheet: 4 frames side by side, 224 x 72:  0 calm, 1 blink, 2 talking (mouth open),\n3 calm with the chest a pixel lower (curvy adult women's breathing follow-through).
menu.gd draws it at 2x with a slow breath, blinks every few seconds and talks
for a moment when the box opens.

Preview: python3 portraits.py  ->  /tmp/portraits_x3.png
"""
from pal import *
import math
import random
import people
import wear_lib as WL

PW, PH = 56, 72
CX = 28                     # face centre line

# who looks older (lines round the eyes and mouth)
AGE = {"npc_otto": 2, "npc_tobin": 2, "npc_ashby": 2, "npc_ines": 2, "npc_maren": 1, "npc_cal": 1,
       "npc_hob": 1, "npc_pryor": 1, "npc_lyle": 1, "npc_thorne": 1}

LIP_DEFAULT = {"w": (196, 104, 104, 255), "wc": (196, 100, 100, 255)}

# hair style -> how it's built: sides length, fringe, extras, volume
HAIR = {
    "long": ("long", "side", (), 1.0), "wavy": ("long", "side", ("wavy",), 1.05),
    "bun": ("ear", "side", ("bun_top",), 1.0), "grey_bun": ("ear", "none", ("bun_top",), 1.0),
    "pony": ("ear", "side", ("pony",), 1.0), "bob": ("chin", "side", (), 1.05),
    "braid": ("ear", "side", ("braid",), 1.0), "short": ("short", "part", (), 0.95),
    "tousled": ("short", "tousled", (), 1.0), "curly": ("chin", "curly", ("curly",), 1.15),
    "bald": ("bald", "none", (), 1.0), "pigtails": ("ear", "bangs", ("pigtails",), 1.0),
    "boy": ("short", "tousled", (), 1.0), "bangs": ("long", "bangs", (), 1.0),
    "pixie": ("short", "side", (), 1.0), "side_shave": ("shoulder", "swept", ("shave",), 1.0),
    "space_buns": ("ear", "bangs", ("space_buns",), 1.0), "high_pony": ("ear", "none", ("high_pony",), 1.0),
    "undercut": ("buzzside", "swept", (), 1.0), "man_bun": ("short", "back", ("man_bun",), 0.95),
    "buzz": ("buzz", "none", (), 0.9), "curtains": ("ear", "curtain", (), 1.0),
}

def inside_ellipse(x, y, cx, cy, rx, ry):
    return ((x + 0.5 - cx) / rx) ** 2 + ((y + 0.5 - cy) / ry) ** 2 <= 1.0

class Canvas:
    def __init__(self):
        self.im = new(PW, PH)
    def put(self, x, y, c):
        if c is not None and 0 <= x < PW and 0 <= y < PH:
            self.im.putpixel((int(x), int(y)), c)
    def get(self, x, y):
        return self.im.getpixel((x, y)) if 0 <= x < PW and 0 <= y < PH else (0, 0, 0, 0)
    def blend(self, x, y, c, a):
        if 0 <= x < PW and 0 <= y < PH:
            o = self.get(x, y)
            if o[3] == 0:
                return
            self.put(x, y, mix(o, c, a))

# ------------------------------------------------------------------ face geometry
def face_shape(kind):
    """-> (top, chin, half_width(y) fn). Women softer, men squarer, children round."""
    if kind == "c":
        top, chin = 15, 40
        def hw(y):
            t = (y - top) / (chin - top)
            if t < 0.15:
                return 8 + t / 0.15 * 3.5
            if t < 0.7:
                return 11.5
            return 11.5 - ((t - 0.7) / 0.3) ** 1.6 * 7.5
        return top, chin, hw
    man = kind in ("m", "mb")
    top, chin = 12, 41
    def hw(y):
        t = (y - top) / (chin - top)
        if t < 0.12:
            return 7 + t / 0.12 * 3.5
        if t < 0.62:
            return 10.5 + (0.6 if man else 0)
        k = (t - 0.62) / 0.38
        if man:
            return 11.1 - k ** 2.2 * 5.6        # squarer jaw
        return 10.5 - k ** 1.5 * 7.2            # tapered chin
    return top, chin, hw

# ------------------------------------------------------------------ body (shoulders and clothes)
def bust_geom(look):
    """-> (rx, ry, centre offset, centre y) of the two forms on a curvy figure."""
    size = look.get("bust", 1)
    if size >= 2:
        size = 2.5          # the portrait reads a little fuller than the 2x walking sprite
    rx, ry, off, byc = 7.6 + (size - 1) * 1.5, 6.2 + (size - 1) * 1.1, 6.6 + (size - 1) * 1.2, 60.5
    if is_sweetheart(look):
        off -= 1.6           # a push-up corset lifts and gathers
        byc -= 3.5
    return rx, ry, off, byc


def is_sweetheart(look):
    """A plunge worn with a corset on a curvy figure reads as an overbust corset."""
    return look["body"] == "wc" and look.get("style", {}).get("neck") == "plunge" and "corset" in overlay_names(look)


def sweet_edge(look, x):
    """Top edge (y) of a sweetheart corset at column x: arcs over each side, a dip in the middle."""
    rx, ry, off, byc = bust_geom(look)
    # one continuous neckline, lowest in the middle and curving gently up toward
    # the sides as the bodice wraps around the body (no notch)
    ax = min(13.0, abs(x + 0.5 - CX))
    return int(round(60.5 - 2.6 * (ax / 13.0) ** 2))   # fixed, independent of the lift


def in_bust(look, x, y):
    rx, ry, off, byc = bust_geom(look)
    return any(((x + 0.5 - (CX + s * off)) / rx) ** 2 + ((y + 0.5 - byc) / ry) ** 2 <= 1.0 for s in (-1, 1))


def body(cv, look, name):
    kind = look["body"]
    mats = look["mats"]
    skin = mats["skin"]
    top = mats["top"]
    sleeve = mats["sleeve"]
    st = look.get("style", {})
    neck = st.get("neck", "crew")
    ovn = overlay_names(look)
    child = kind == "c"
    sh_y = 47 if not child else 49
    # neck
    for y in range(36, sh_y + 3):
        nw = 5 if kind in ("w", "wc") else 6 if kind == "m" else 7
        if child:
            nw = 5
        for x in range(CX - nw, CX + nw):
            c = skin[2]
            if x >= CX + nw - 2:
                c = skin[1]
            if y < 41 and abs(x + 0.5 - CX) < nw - 0.5 - (40 - y) * 0.6:
                c = skin[1]                              # soft shadow under the jaw
            cv.put(x, y, c)
    # torso silhouette: shoulders sloping out from the neck
    sw = {"w": 22, "wc": 23, "m": 24, "mb": 27, "c": 18}[kind]
    for y in range(sh_y - 2, PH):
        t = min(1.0, (y - (sh_y - 2)) / 6.0)
        half = 7 + (sw - 7) * (1 - (1 - t) ** 2)
        for x in range(int(CX - half), int(CX + half) + 1):
            u = (x + 0.5 - CX) / half
            is_sleeve = abs(u) > 0.74 and y > sh_y + 1
            r = sleeve if is_sleeve else top
            i = 2
            if u < -0.55:
                i = 3
            if u > 0.5:
                i = 1
            if y == sh_y - 2 or (y == sh_y - 1 and abs(u) > 0.4):
                i = min(4, i + 1)
            if is_sleeve and abs(abs(u) - 0.74) < 0.04:
                i = 0                                   # seam where the sleeve meets the body
            c = r[i]
            pat = st.get("top_pattern")
            if pat and not is_sleeve or (pat and is_sleeve):
                p2 = mats.get("pattern", top)
                if pat == "plaid":
                    if x % 6 in (0, 1) or y % 6 in (0, 1):
                        c = mix(c, p2[i], 0.45)
                    if x % 6 == 0 and y % 6 == 0:
                        c = mix(c, p2[0], 0.5)
                elif pat == "stripes" and y % 4 < 2:
                    c = p2[i]
                elif pat == "ringer" and abs(u) > 0.88:
                    c = p2[i]
            cv.put(x, y, c)
    # sleeveless: bare shoulders and arms at the sides
    if st.get("sleeves") == "none":
        for y in range(sh_y, PH):
            t = min(1.0, (y - (sh_y - 2)) / 6.0)
            half = 7 + (sw - 7) * (1 - (1 - t) ** 2)
            for x in range(int(CX - half), int(CX + half) + 1):
                u = (x + 0.5 - CX) / half
                if abs(u) > 0.7:
                    cv.put(x, y, skin[3] if u < 0 else skin[1])
    # neckline openings
    def skin_px(x, y, shade=2):
        cv.put(x, y, skin[shade])
    curvy = kind == "wc" and not child
    sweet = is_sweetheart(look)
    if sweet:
        # bare neck and shoulders sloping out to the open cardigan, so the
        # neck flows into the chest instead of meeting a flat box
        def open_half(y):
            return min(12.0, 5.5 + (y - (sh_y - 3)) * 1.5)
        for y in range(sh_y - 2, PH):
            oh = open_half(y)
            for x in range(int(CX - oh), int(CX + oh) + 1):
                if y >= sweet_edge(look, max(CX - 12, min(CX + 12, x))) or not cv.get(x, y)[3]:
                    continue
                u = (x + 0.5 - CX) / max(1.0, oh)
                skin_px(x, y, 1 if u > 0.72 else 2)
            if y < sweet_edge(look, CX - 12):
                cv.put(int(CX - oh) - 1, y, top[0])     # the cardigan's edge
                cv.put(int(CX + oh) + 1, y, top[0])
        # collarbones from the throat out to the shoulders, a small hollow between
        for s_ in (-1, 1):
            for k in range(2, 10):
                x = CX + s_ * k - (1 if s_ < 0 else 0)
                y = sh_y - 1 + k // 4
                if cv.get(x, y + 1) in skin and 4 <= k <= 7 and not sweet:
                    cv.put(x, y + 1, mix(skin[2], skin[1], 0.6))   # a faint line under the bone
        cv.put(CX, sh_y - 1, skin[1])
        cv.put(CX - 1, sh_y - 1, skin[1])
        # the shadow of the jaw and neck falling on the chest, to the right
        for y in range(sh_y - 2, sh_y + 1):
            for x in range(CX + 3, CX + 6):
                if cv.get(x, y) == skin[2]:
                    cv.put(x, y, skin[1])
    elif neck == "crew" or child:
        for x in range(CX - 6, CX + 6):
            cv.put(x, sh_y - 1, top[0])
    else:
        depth = {"v": 7, "deep_v": 10, "plunge": 12, "scoop": 5, "square": 5, "off": 3}.get(neck, 0)
        if curvy and neck in ("deep_v", "plunge"):
            depth += 3
        width = {"v": 6, "deep_v": 6, "plunge": 7, "scoop": 9, "square": 8, "off": 18}.get(neck, 6)
        if curvy and neck == "deep_v":
            width = 9                                   # a wider V shows more chest
        for y in range(sh_y - 2, sh_y - 2 + depth + 1):
            k = (y - (sh_y - 2)) / max(1, depth)
            if neck in ("v", "deep_v", "plunge"):
                half = width * (1 - k)
            elif neck == "scoop":
                half = width * math.sqrt(max(0.0, 1 - k * k))
            elif neck == "square":
                half = width
            else:
                half = width
            for x in range(int(CX - half), int(CX + half) + 1):
                u = (x + 0.5 - CX) / max(1.0, half)
                shade = 1 if (u > 0.7 or y == sh_y - 2) else 2
                skin_px(x, y, shade)
            # a dark edge where cloth meets skin
            cv.put(int(CX - half) - 1, y, top[0])
            cv.put(int(CX + half) + 1, y, top[0])
        if neck == "square":
            for x in range(CX - width - 1, CX + width + 2):
                cv.put(x, sh_y - 2 + depth + 1, top[0])
        if neck in ("deep_v", "plunge") and curvy:
            # a soft shadow line down the centre, lightly shaded collarbones
            for y in range(sh_y + depth - 5, sh_y - 2 + depth):
                cv.put(CX, y, skin[1])
        # collarbones: a lit ridge with a soft shadow under it, sloping to the shoulders
        for s_ in ((-1, 1) if neck != "square" else ()):
            for k in range(2, 7):
                x = CX + s_ * k - (1 if s_ < 0 else 0)
                y = sh_y - 1 + (k >= 5)
                if cv.get(x, y) in (skin[1], skin[2]):
                    cv.put(x, y, skin[3] if s_ < 0 else skin[2])
                if cv.get(x, y + 1) in (skin[1], skin[2], skin[3]):
                    cv.put(x, y + 1, skin[1])
    def shade_bust():
        # A fuller figure: two rounded forms, lit from the upper left. The light is
        # layered over whatever is already drawn (plaid, stripes, skin) instead of
        # replacing it, so patterns carry on across the chest. look["bust"] 1..2.
        rx, ry, off, byc = bust_geom(look)
        lx, ly, lz = -0.45, -0.55, 0.70
        snap = {(x, y): cv.get(x, y) for y in range(sh_y, PH) for x in range(CX - 20, CX + 21)}
        for y in range(sh_y, PH):
            for x in range(CX - 20, CX + 21):
                c = snap[(x, y)]
                if not c[3]:
                    continue
                on_skin = c in skin
                rmp = skin if on_skin else top
                best = None
                for side in (-1, 1):
                    nx = (x + 0.5 - (CX + side * off)) / rx
                    ny = (y + 0.5 - byc) / ry
                    d = nx * nx + ny * ny
                    if best is None or d < best[0]:
                        best = (d, nx, ny, side)
                d, nx, ny, side = best
                if d <= 1.0:
                    nz = math.sqrt(max(0.0, 1 - d))
                    lam = nx * lx + ny * ly + nz * lz
                    dark_cloth = not on_skin and sum(rmp[2][:3]) < 330
                    patterned = not on_skin and st.get("top_pattern")
                    soft = 0.55 if (not on_skin and sum(rmp[2][:3]) > 560) else 1.0   # pale cloth: gentler shadows
                    if lam > 0.82:
                        c = mix(c, rmp[-1], 0.0 if patterned else 0.55 if dark_cloth else 0.3)   # highlight
                    elif lam > 0.6:
                        c = mix(c, rmp[-1], 0.0 if patterned else 0.25 if dark_cloth else 0.12)
                    elif lam < 0.05:
                        c = mix(c, rmp[0], 0.65 * soft)  # underside
                    elif lam < 0.28:
                        c = mix(c, rmp[0], 0.35 * soft)
                    if d > 0.8 and ny > (0.3 if on_skin else 0.6):
                        c = mix(c, rmp[0], 0.6 if on_skin else 0.4 if dark_cloth else 0.25)   # lower contour
                    elif d > 0.8 and side * nx > 0.7 and ny > 0.0 and not on_skin:
                        c = mix(c, rmp[0], 0.25)         # the outer side turning away
                    if sweet and on_skin:
                        if d > 0.8 and ny < -0.15 and side * nx < 0.45:
                            c = mix(c, rmp[1], 0.55 if d > 0.9 else 0.3)   # the tops rounding over
                        if d < 0.45 and nx < 0.15 and ny < 0.25:
                            c = mix(c, rmp[-1], 0.6)     # a bright highlight: more pop
                        if d < 0.15:
                            c = mix(c, rmp[-1], 0.4)     # the nearest point, brightest
                        if d > 0.55 and side * nx > 0.35:
                            c = mix(c, rmp[1], 0.35 + 0.4 * (d - 0.55))   # sides falling away: depth

                        if side * nx < -0.6 and d > 0.7 and ny > -0.1:
                            c = mix(c, rmp[1], 0.4)      # pressed together
                    # between them: a cleavage shadow, strongest in a low neckline
                    if sweet and on_skin:
                        e = sweet_edge(look, CX)
                        if x == CX and y > e - 9:
                            c = mix(c, rmp[0], 0.3 + 0.06 * (y - (e - 9)))   # deepening toward the corset
                        elif abs(x - CX) == 1 and y > e - 5:
                            c = mix(c, rmp[1], 0.5)                          # soft sides of the cleft
                        elif abs(x - CX) in (2, 3) and y > e - 2:
                            c = mix(c, rmp[1], 0.35)                         # the curves meeting
                    elif abs(x + 0.5 - CX) < 1.0 and ny > -0.6:
                        c = mix(c, rmp[0], 0.7 if on_skin else 0.4 * soft)
                    elif on_skin and abs(x + 0.5 - CX) < 2.0 and ny > -0.3 and not sweet:
                        c = mix(c, rmp[0], 0.3)
                elif d <= 1.35 and ny > 0.55:
                    c = mix(c, rmp[0], 0.4)              # shadow cast on the cloth below
                else:
                    continue
                cv.put(x, y, c)
    if curvy and not sweet:
        shade_bust()
    # clothing overlays
    if "jacket" in ovn or "coat_m" in ovn or "robe_w" in ovn:
        jr = overlay_ramp(look, ("jacket", "coat_m", "robe_w"))
        for y in range(sh_y - 2, PH):
            t = min(1.0, (y - (sh_y - 2)) / 6.0)
            half = 7 + (sw - 7) * (1 - (1 - t) ** 2) + 1
            open_half = 6 + (y - sh_y) * 0.35 if "robe_w" not in ovn else 3
            for x in range(int(CX - half), int(CX + half) + 1):
                if abs(x + 0.5 - CX) < open_half:
                    continue
                u = (x + 0.5 - CX) / half
                i = 3 if u < -0.55 else 1 if u > 0.5 else 2
                cv.put(x, y, jr[i])
            # lapels: a lighter fold along the opening
            for s in (-1, 1):
                lx = int(CX + s * open_half)
                cv.put(lx if s < 0 else lx, y, jr[4] if s < 0 else jr[3])
                cv.put(lx - s, y, jr[0])
    if "hoodie" in ovn:
        hr = overlay_ramp(look, ("hoodie",))
        for y in range(sh_y - 4, sh_y + 2):
            for x in range(CX - 11, CX + 12):
                if abs(x + 0.5 - CX) > 6 - (y - sh_y + 4) * 0.3:
                    i = 3 if x < CX else 1
                    cv.put(x, y, hr[i])
        for s in (-3, 3):
            for y in range(sh_y + 1, sh_y + 9):
                cv.put(CX + s, y, hr[4])
            cv.put(CX + s, sh_y + 9, (230, 230, 230, 255))
    if "corset" in ovn:
        cr = overlay_ramp(look, ("corset",))
        lace = overlay_trim(look, "corset") or cr
        # an underbust corset: its top edge follows the curve under the bust
        wc_ = look["body"] == "wc"
        for x in range(CX - 13, CX + 14):
            top_y = 63
            if sweet:
                top_y = sweet_edge(look, max(CX - 12, min(CX + 12, x)))
            elif wc_:
                while top_y < PH and in_bust(look, x, top_y):
                    top_y += 1
            u = (x + 0.5 - CX) / 13
            for y in range(top_y, PH):
                c = cr[3] if u < -0.5 else cr[1] if u > 0.5 else cr[2]
                if y == top_y:
                    c = lace[3]                         # lace trim along the edge
                cv.put(x, y, c)
        cy0 = 63
        while wc_ and cy0 < PH and in_bust(look, CX, cy0):
            cy0 += 1
        if sweet:
            shade_bust()                               # the corset itself is shaped by the bust
            # crisp edges: a clean darker line around the outer and lower curve of
            # each side, a lighter one over the tops, and one sharp cleavage line
            rx, ry, off, byc = bust_geom(look)
            def inside(px, py, sd):
                return ((px + 0.5 - (CX + sd * off)) / rx) ** 2 + ((py + 0.5 - byc) / ry) ** 2 <= 1.0
            line = {}
            for sd in (-1, 1):
                for y in range(sh_y, PH):
                    for x in range(CX - 20, CX + 21):
                        if not inside(x, y, sd) or not cv.get(x, y) in skin and cv.get(x, y)[3] == 0:
                            continue
                        if all(inside(x + dx, y + dy, sd) for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1))):
                            continue
                        ny = (y + 0.5 - byc) / ry
                        nx = (x + 0.5 - (CX + sd * off)) / rx
                        if sd * nx < -0.3 and ny > -0.4:
                            continue                   # the inner sides meet in the cleavage line instead
                        line[(x, y)] = 0.8 if (ny > -0.1 or sd * nx > 0.5) else 0.5
            for (x, y), a in line.items():
                if y < sweet_edge(look, max(CX - 12, min(CX + 12, x))) and cv.get(x, y) in skin:
                    cv.put(x, y, mix(cv.get(x, y), skin[0], a))
            e_ = sweet_edge(look, CX)
            for y in range(int(byc - ry * 0.35), e_):
                cv.put(CX, y, mix(skin[2], skin[0], 0.55 + 0.04 * (y - (byc - ry * 0.35))))
            for x in range(CX - 13, CX + 14):
                e_ = sweet_edge(look, max(CX - 12, min(CX + 12, x)))
                cv.put(x, e_, lace[3])                 # the trim stays one clean line
                if abs(x + 0.5 - CX) < 11:
                    for k, a in ((1, 0.45),):
                        cv.put(x, e_ + k, mix(cv.get(x, e_ + k), (6, 4, 8, 255), a))   # shadow cast by the bust
        for y in range(cy0 + 1, PH):
            cv.put(CX - 1 + (y % 2) * 2, y, lace[4])
        if not wc_:
            for x in range(CX - 13, CX + 14):
                cv.put(x, 63, lace[3] if x % 2 else cr[0])
    if "vest_m" in ovn or "vest_w" in ovn:
        vr = overlay_ramp(look, ("vest_m", "vest_w"))
        for y in range(sh_y, PH):
            for x in range(CX - 15, CX + 16):
                ax = abs(x + 0.5 - CX)
                if 4 + (y - sh_y) * 0.25 < ax < 14:
                    cv.put(x, y, vr[3] if x < CX else vr[1])
        for y in range(sh_y + 8, PH, 4):
            cv.put(CX - 5, y, (220, 190, 90, 255))
    if "apron_m" in ovn or "apron_w" in ovn or "overalls" in ovn:
        ar = overlay_ramp(look, ("apron_m", "apron_w", "overalls"))
        for s in (-1, 1):
            for y in range(sh_y - 2, 58):
                x = CX + s * (9 - (y - sh_y) * 0.15)
                cv.put(int(x), y, ar[3]); cv.put(int(x) + 1, y, ar[2]); cv.put(int(x) + 2, y, ar[1])
        for y in range(56, PH):
            for x in range(CX - 9, CX + 10):
                cv.put(x, y, ar[3] if x < CX - 4 else ar[2] if x < CX + 6 else ar[1])
        for x in range(CX - 9, CX + 10):
            cv.put(x, 56, ar[4])
        if "overalls" in ovn:
            for s in (-1, 1):
                cv.put(CX + s * 7, 57, (220, 200, 120, 255))
    if "collar_m" in ovn or "collar" in ovn:
        cr = overlay_ramp(look, ("collar_m", "collar"))
        for k in range(5):
            cv.put(CX - 2 - k, sh_y - 2 + k, cr[4]); cv.put(CX - 3 - k, sh_y - 2 + k, cr[3])
            cv.put(CX + 2 + k, sh_y - 2 + k, cr[3]); cv.put(CX + 3 + k, sh_y - 2 + k, cr[2])
        if "jacket" in ovn and "collar_m" in ovn:
            # a white shirt and a dark tie under the suit jacket
            for y in range(sh_y - 1, PH):
                for x in range(CX - 5, CX + 6):
                    if abs(x + 0.5 - CX) < 5:
                        cv.put(x, y, (236, 234, 230, 255) if x < CX + 2 else (206, 204, 204, 255))
                cv.put(CX, y, (120, 30, 40, 255)); cv.put(CX + 1, y, (80, 20, 30, 255))
    if "shawl" in ovn:
        sr = overlay_ramp(look, ("shawl",))
        for y in range(sh_y - 2, PH):
            for x in range(CX - 26, CX + 27):
                ax = abs(x + 0.5 - CX)
                if ax > 6 + (y - sh_y) * 0.9 and cv.get(x, y)[3]:
                    cv.put(x, y, sr[3] if x < CX else sr[1])
        for x in range(CX - 26, CX + 27, 3):
            cv.put(x, PH - 1, sr[4])
    if "kerchief" in ovn and name not in ("npc_maren",):
        kr = overlay_ramp(look, ("kerchief",))
        for y in range(sh_y - 3, sh_y + 4):
            for x in range(CX - 8, CX + 9):
                if abs(x + 0.5 - CX) < 8 - (y - sh_y + 3) * 0.9:
                    cv.put(x, y, kr[3] if (x + y) % 3 else kr[4])
    if "scarf" in ovn:
        sr = overlay_ramp(look, ("scarf",))
        for y in range(sh_y - 4, sh_y + 2):
            for x in range(CX - 9, CX + 10):
                cv.put(x, y, sr[3] if (x + y) % 4 else sr[2])
    if "choker" in ovn:
        ck = overlay_ramp(look, ("choker",))
        charm = overlay_trim(look, "choker", key="charm")
        nw = 5
        for x in range(CX - nw, CX + nw):
            cv.put(x, 41, ck[1]); cv.put(x, 42, ck[2])
        if charm:
            cv.put(CX - 1, 43, charm[4]); cv.put(CX, 43, charm[3]); cv.put(CX - 1, 44, charm[2])

# ------------------------------------------------------------------ head
def head(cv, look, name, frame):
    kind = look["body"]
    mats = look["mats"]
    skin = mats["skin"]
    child = kind == "c"
    woman = kind in ("w", "wc")
    top, chin, hw = face_shape(kind)
    # ears
    ey = 27 if not child else 29
    for y in range(ey - 3, ey + 4):
        for s in (-1, 1):
            x0 = CX + s * int(hw(y) + 0.5)
            for k in range(2):
                x = x0 + s * k
                cv.put(x, y, skin[1] if k == 1 or s > 0 else skin[2])
        cv.put(CX - int(hw(ey) + 0.5) - 1, ey, skin[0])
        cv.put(CX + int(hw(ey) + 0.5) + 1, ey, skin[0])
    # face: shaded like a rounded form lit from the upper left
    for y in range(top, chin + 1):
        h = hw(y)
        for x in range(int(CX - h), int(CX + h) + 1):
            u = (x + 0.5 - CX) / max(1.0, h)
            v = (y - top) / (chin - top)
            light = -u * 0.8 - (0.15 if v < 0.25 else 0) + (0.25 if v > 0.85 else 0) * -1
            c = skin[2]
            if light > 0.45:
                c = mix(skin[2], skin[3], 0.5)        # a gentle lit side, no dither blotches
            if light > 0.78 and v < 0.7:
                c = skin[3]
            if light < -0.5:
                c = skin[1]
            if light < -0.82:
                c = skin[0]
            cv.put(x, y, c)
    # jaw shadow under the chin edge (right side)
    for y in range(chin - 6, chin + 1):
        h = hw(y)
        cv.put(int(CX + h), y, skin[0])
    # cheeks: a warm blush for women and children
    eye_y = 27 if not child else 29
    if woman or child:
        for s in (-1, 1):
            for dx in range(-2, 3):
                for dy in range(0, 2):
                    cv.blend(CX + s * 8 + dx, eye_y + 5 + dy, (230, 110, 110, 255), 0.18 if abs(dx) < 2 else 0.1)
    # brows
    hair = look.get("hair", (None, mats["top"]))[1]
    brow = hair if look.get("hair", (None,))[0] not in ("bald",) else hair
    bcol = brow[0] if brow else (40, 30, 30, 255)
    by = eye_y - 4
    for s in (-1, 1):
        ex = CX + s * 6
        pts = [(-3, 1), (-2, 0), (-1, 0), (0, 0), (1, 0), (2, 1)] if woman else [(-3, 0), (-2, 0), (-1, 0), (0, 0), (1, 0), (2, 0)]
        for (dx, dy) in pts:
            x = ex + (dx if s > 0 else -dx)
            cv.put(x, by + dy, bcol)
            if not woman and not child:
                cv.put(x, by + dy + 1, mix(bcol, skin[1], 0.5))   # thicker brows on men
    # eyes
    iris = mats["eyes"]
    iris_r = [mix(iris, (0, 0, 0, 255), 0.45), iris, mix(iris, (255, 255, 255, 255), 0.35)]
    white = (246, 242, 236, 255)
    lash = (34, 22, 28, 255)
    liner = mats.get("liner")
    for s in (-1, 1):
        ex = CX + s * 6
        if frame == 1:
            # closed: a curved lid line with lashes
            for dx in range(-2, 3):
                cv.put(ex + dx, eye_y + 1, lash)
            cv.put(ex - 2 * s * -1, eye_y + 1, lash)
            if woman:
                cv.put(ex + 3 * s, eye_y, lash)
            continue
        w = 3 if not child else 3
        # sclera
        for dx in range(-w + 1, w):
            for dy in range(0, 3 if not child else 4):
                cv.put(ex + dx, eye_y + dy, white)
        # iris: 2 wide, 3 tall, looking slightly toward the viewer's centre
        ix = ex - (s > 0)
        rows = 3 if not child else 4
        for dy in range(rows):
            cv.put(ix, eye_y + dy, iris_r[1] if dy > 0 else iris_r[0])
            cv.put(ix + 1, eye_y + dy, iris_r[0] if dy == 0 else iris_r[1] if dy < rows - 1 else iris_r[2])
        cv.put(ix, eye_y + 1, (14, 10, 16, 255))       # pupil
        cv.put(ix + 1, eye_y + 1, iris_r[0])
        cv.put(ix, eye_y, (255, 255, 255, 255))        # catch-light
        # upper lid and lashes, lower lid
        for dx in range(-w, w + 1):
            cv.put(ex + dx, eye_y - 1, lash if woman or child or abs(dx) < w else skin[0])
        if woman:
            cv.put(ex + s * (w + 1), eye_y - 2, lash)     # flick of lashes at the outer corner
            cv.put(ex + s * w, eye_y - 2, lash)
        if liner:
            cv.put(ex + s * (w + 1), eye_y - 1, liner)
            cv.put(ex + s * (w + 2), eye_y - 2, liner)
            for dx in range(-w + 1, w):
                cv.put(ex + dx, eye_y + rows, liner)
        else:
            for dx in range(-w + 2, w):
                cv.put(ex + dx, eye_y + rows, skin[1])
        cv.put(ex - s * w, eye_y + 1, skin[1])        # inner corner
    # nose: shadow on the right of the bridge, a lit tip, nostrils
    ny = eye_y + 2
    nl = 6 if not child else 4
    for y in range(ny, ny + nl):
        cv.put(CX + 1, y, skin[1])
    cv.put(CX - 1, ny + nl - 1, skin[3])
    cv.put(CX, ny + nl, skin[1]); cv.put(CX + 1, ny + nl, skin[0]); cv.put(CX - 2, ny + nl, skin[1])
    if child:
        cv.put(CX + 1, ny + nl - 1, skin[1])
    # mouth
    my = ny + nl + 3 if not child else ny + nl + 2
    lips = mats.get("lips") or LIP_DEFAULT.get(kind)
    talk = frame == 2
    if woman and lips:
        up = mix(lips, (0, 0, 0, 255), 0.2)
        lo = lips
        hi = mix(lips, (255, 255, 255, 255), 0.35)
        for dx in range(-3, 4):
            cv.put(CX + dx, my, up if abs(dx) < 3 else mix(up, skin[1], 0.5))
        for dx in range(-2, 3):
            cv.put(CX + dx, my + 1, lo)
        cv.put(CX - 1, my + 1, hi)
        cv.put(CX, my - 1, mix(up, skin[2], 0.6))         # cupid's bow
        if talk:
            for dx in range(-2, 3):
                cv.put(CX + dx, my + 1, (90, 30, 40, 255))
            for dx in range(-2, 3):
                cv.put(CX + dx, my + 2, lo)
            cv.put(CX - 1, my + 1, (240, 230, 225, 255))
    else:
        line_c = mix(skin[0], (90, 40, 40, 255), 0.4)
        for dx in range(-3, 3):
            cv.put(CX + dx, my, line_c)
        cv.put(CX - 4, my - 1, skin[1]); cv.put(CX + 3, my - 1, skin[1])
        cv.put(CX - 1, my + 1, skin[1]); cv.put(CX, my + 1, skin[1])
        if talk:
            for dx in range(-2, 2):
                cv.put(CX + dx, my + 1, (80, 30, 36, 255))
            cv.put(CX - 1, my + 2, skin[1]); cv.put(CX, my + 2, skin[1])
    # age lines
    age = AGE.get(name, 0)
    if age:
        for s in (-1, 1):
            cv.put(CX + s * 10, eye_y + 1, skin[1]); cv.put(CX + s * 10, eye_y + 2, skin[1])
            cv.put(CX + s * 4, my - 2, skin[1])
            if age > 1:
                cv.put(CX + s * 5, my - 1, skin[1]); cv.put(CX + s * 5, my, skin[1])
                cv.put(CX + s * 7, eye_y + 4, skin[1])
        if age > 1:
            for dx in range(-3, 4, 2):
                cv.put(CX + dx, top + 5, skin[1])
    return top, chin, hw, eye_y, my

def beard(cv, look, chin, hw, my):
    if "beard" not in look:
        return
    kind, r = look["beard"]
    if kind == "stubble":
        for y in range(my - 3, chin + 1):
            h = hw(y)
            for x in range(int(CX - h) + 1, int(CX + h)):
                if y < my - 1 and abs(x - CX) < 5:
                    if y == my - 2 and (x + y) % 2 == 0:
                        cv.blend(x, y, r[1], 0.35)
                    continue
                if (x * 3 + y * 7) % 3 == 0 and (y > my or abs(x - CX) > 4):
                    cv.blend(x, y, r[1], 0.55)
        return
    if kind in ("full", "moustache"):
        # moustache over the upper lip
        for dx in range(-5, 6):
            y = my - 1 - (1 if abs(dx) < 4 else 0)
            cv.put(CX + dx, y, r[2] if dx < 0 else r[1])
            cv.put(CX + dx, y + 1 if abs(dx) > 3 else y, r[1])
    if kind == "full":
        for y in range(my - 8, chin + 4):
            h = hw(min(y, chin)) + (0 if y < chin else -(y - chin) * 1.5)
            for x in range(int(CX - h), int(CX + h) + 1):
                ax = abs(x + 0.5 - CX)
                if y < my - 1 and ax < h - 3:
                    continue           # cheeks above the moustache line stay bare
                if my - 1 <= y <= my + 1 and ax < 4:
                    continue           # the mouth shows through
                u = (x + 0.5 - CX) / max(1.0, h)
                i = 3 if u < -0.4 else 1 if u > 0.4 else 2
                if (x + y * 2) % 5 == 0:
                    i = max(0, i - 1)
                cv.put(x, y, r[i])

# ------------------------------------------------------------------ hair
def hair_mask(look, top, chin, hw):
    """-> dict of (x, y) -> layer ('back' behind the head, 'front' over it)."""
    style = look.get("hair", ("bald", None))[0]
    sides, fringe, extras, vol = HAIR.get(style, ("short", "part", (), 1.0))
    kind = look["body"]
    child = kind == "c"
    back, front = set(), set()
    hcy = top + 11
    rx = 13.5 * vol + (0.5 if kind in ("m", "mb") else 0)
    ry = 13.5 * vol
    cap_top = top - 3 if style not in ("buzz", "bald") else top - 1
    # the cap of hair over the skull
    if sides != "bald":
        for y in range(cap_top - 2, hcy + 4):
            for x in range(CX - 18, CX + 19):
                if inside_ellipse(x, y, CX, hcy - (2 if style != "buzz" else 0), rx, ry + (1 if style != "buzz" else -1)):
                    front.add((x, y))
    # hairline: uncover the forehead below it
    eye_y = 27 if not child else 29
    hairline = {"none": top + 6, "part": top + 6, "side": top + 7, "bangs": eye_y - 6, "tousled": top + 8,
                "curly": top + 6, "swept": top + 6, "curtain": top + 7, "back": top + 5}.get(fringe, top + 6)
    for (x, y) in list(front):
        if y >= hairline and abs(x + 0.5 - CX) < hw(y) - 0.5:
            fy = hairline
            if fringe == "side":
                fy = hairline + int(max(0, (CX + 6 - x)) * 0.5)        # swept from the left, longer on the left
            elif fringe == "swept":
                fy = hairline + int(max(0, (x - CX + 2)) * 0.45)
            elif fringe == "curtain":
                fy = hairline + int(abs(x + 0.5 - CX) * 0.55)        # parted in the middle
                if abs(x + 0.5 - CX) < 1.5:
                    fy = hairline - 2
            elif fringe == "tousled":
                fy = hairline + (2 if (x // 2) % 3 == 0 else 0)
            elif fringe == "curly":
                fy = hairline + (1 if (x // 3) % 2 else 0)
            elif fringe == "bangs":
                fy = hairline + (1 if x % 4 == 0 else 0)
            if y >= fy:
                front.discard((x, y))
    # sides hanging past the face
    side_len = {"ear": eye_y + 2, "short": eye_y - 1, "chin": chin + 1, "shoulder": chin + 9, "long": PH,
                "buzzside": eye_y - 2, "buzz": eye_y - 3, "bald": eye_y + 3}.get(sides, eye_y)
    for y in range(hcy - 2, side_len):
        h = hw(min(y, chin)) if y <= chin else hw(chin) + 2
        w_side = {"ear": 2.5, "short": 2.0, "chin": 4.0, "shoulder": 4.0, "long": 4.5, "buzzside": 1.5, "buzz": 1.2, "bald": 2.0}.get(sides, 2)
        if sides == "long" and y > chin:
            w_side = 5 + min(4, (y - chin) * 0.3)
        for s in (-1, 1):
            if "shave" in extras and s < 0:
                continue
            inner = h - (0.5 if y < eye_y - 2 else -0.2)
            for k in range(int(w_side + 1)):
                x = int(CX + s * (inner + k))
                if sides == "bald" and y < eye_y - 3:
                    continue
                # on curvy women long hair is swept back over the shoulders below the
                # jaw so the neckline reads; others keep the strands falling in front
                tucked = kind == "wc" and sides in ("long", "shoulder") and y > chin + 3 and k < w_side - 2
                (back if tucked else front).add((x, y))
        if sides == "long" and y > chin - 2:
            # the back mass falls behind the shoulders
            for x in range(int(CX - h - 6), int(CX + h + 7)):
                back.add((x, y))
    if sides in ("chin", "shoulder", "long"):
        for y in range(hcy - 4, side_len):
            h = hw(min(y, chin))
            for x in range(int(CX - h - 5), int(CX + h + 6)):
                if abs(x + 0.5 - CX) >= h - 0.5:
                    back.add((x, y))
    if "shave" in extras:
        for (x, y) in list(front):
            if x < CX - 5 and y > top + 3:
                front.discard((x, y))
    # extras
    if "bun_top" in extras:
        for y in range(cap_top - 9, cap_top + 1):
            for x in range(CX - 6, CX + 7):
                if inside_ellipse(x, y, CX + 1, cap_top - 4, 5.5, 4.5):
                    front.add((x, y))
    if "man_bun" in extras:
        for y in range(cap_top - 7, cap_top + 1):
            for x in range(CX - 5, CX + 6):
                if inside_ellipse(x, y, CX + 2, cap_top - 3, 4, 3.5):
                    front.add((x, y))
    if "space_buns" in extras:
        for s in (-1, 1):
            for y in range(cap_top - 6, cap_top + 5):
                for x in range(CX - 20, CX + 21):
                    if inside_ellipse(x, y, CX + s * 10, cap_top, 4.5, 4.5):
                        front.add((x, y))
    if "pony" in extras:
        for y in range(hcy, hcy + 22):
            for x in range(CX + 12, CX + 20):
                if inside_ellipse(x, y, CX + 15.5 - (y - hcy) * 0.05, hcy + 10, 3.2 - abs(y - hcy - 10) * 0.08, 11):
                    back.add((x, y))
    if "high_pony" in extras:
        for y in range(cap_top - 8, hcy + 16):
            for x in range(CX + 4, CX + 22):
                if inside_ellipse(x, y, CX + 13, hcy + 2, 4.5 - max(0, y - hcy) * 0.08, 16):
                    back.add((x, y))
        for y in range(cap_top - 3, cap_top + 3):
            for x in range(CX + 6, CX + 14):
                if inside_ellipse(x, y, CX + 10, cap_top, 4, 3):
                    front.add((x, y))
    if "pigtails" in extras:
        for s in (-1, 1):
            for y in range(eye_y - 2, eye_y + 16):
                for x in range(CX - 24, CX + 25):
                    if inside_ellipse(x, y, CX + s * 17, eye_y + 6, 4.5, 8):
                        back.add((x, y))
    if "braid" in extras:
        for y in range(chin - 6, PH - 4):
            for x in range(CX - 18, CX - 9):
                if inside_ellipse(x, y, CX - 13.5, y // 4 * 4 + 2, 3.3, 2.6):
                    front.add((x, y))
    if "curly" in extras:
        # lumpy outline: add bobbles round the edge
        edge = [(x, y) for (x, y) in front if (x + 1, y) not in front or (x - 1, y) not in front or (x, y - 1) not in front]
        rnd = random.Random(5)
        for (x, y) in edge:
            if rnd.random() < 0.35:
                for (dx, dy) in ((1, 0), (-1, 0), (0, -1)):
                    if abs(x + dx - CX) > hw(min(max(y, top), chin)) - 1 or y < hairline:
                        front.add((x + dx, y + dy))
    if "wavy" in extras:
        for (x, y) in list(back):
            if (y // 3) % 2 == 0 and abs(x + 0.5 - CX) > 16:
                back.discard((x, y))
    return back, front, hcy, rx, hairline

def paint_hair(cv, look, cells, hcy, rx, layer, style):
    r = look["hair"][1]
    rnd = random.Random(hash(style) & 0xffff)
    curly = style in ("curly",)
    for (x, y) in cells:
        dx, dy = x + 0.5 - CX, y + 0.5 - (hcy - 4)
        # lit from the upper left, a sheen band across the crown
        light = -dx / (rx + 2) * 0.9 - dy / 26.0
        i = 2
        if light > 0.35:
            i = 3
        if light < -0.35:
            i = 1
        if layer == "back":
            i = max(0, i - 1)
        sheen = abs(math.hypot(dx * 0.9, dy + 3) - 9.5) < 1.0 and dy < 2 and dx < 6
        if sheen and layer == "front":
            i = 4 if (x + y) % 3 else 3
        # strands
        if not curly and (x * 7 + int(y * 0.3)) % 5 == 0 and i > 0:
            i -= 1
        if curly and ((x // 2 + y // 2) % 3 == 0):
            i = max(0, i - 1)
        if curly and ((x + y) % 5 == 0):
            i = min(4, i + 1)
        cv.put(x, y, r[max(0, min(4, i))])

# ------------------------------------------------------------------ hats and extras
def overlay_names(look):
    inv = {id(v): k for k, v in WL.P.items()}
    out = []
    for o in look.get("overlays", []):
        out.append(o.get("proc") or inv.get(id(o.get("piece")), "?"))
    return out

def overlay_ramp(look, names):
    inv = {id(v): k for k, v in WL.P.items()}
    for o in look.get("overlays", []):
        n = o.get("proc") or inv.get(id(o.get("piece")))
        if n in names:
            return o["ramp"]
    return look["mats"]["top"]

def overlay_trim(look, name, key="lace"):
    inv = {id(v): k for k, v in WL.P.items()}
    for o in look.get("overlays", []):
        n = o.get("proc") or inv.get(id(o.get("piece")))
        if n == name:
            return o.get(key) or o.get("trim")
    return None

def headwear(cv, look, top, hw, eye_y, hcy):
    ovn = overlay_names(look)
    r = lambda n: overlay_ramp(look, (n,))
    if "beanie" in ovn:
        b = r("beanie")
        for y in range(top - 6, top + 7):
            for x in range(CX - 15, CX + 16):
                if inside_ellipse(x, y, CX, top + 6, 14.5, 12) and y < top + 7:
                    i = 3 if x < CX - 3 else 2 if x < CX + 6 else 1
                    if x % 3 == 0:
                        i = max(0, i - 1)                    # knit ribs
                    cv.put(x, y, b[i])
        for y in range(top + 4, top + 8):
            for x in range(CX - 14, CX + 15):
                cv.put(x, y, b[3] if (x % 2) else b[2])
    if "cap_back" in ovn or "cap" in ovn:
        b = r("cap_back") if "cap_back" in ovn else r("cap")
        for y in range(top - 5, top + 5):
            for x in range(CX - 14, CX + 15):
                if inside_ellipse(x, y, CX, top + 5, 13.5, 10) and y < top + 5:
                    cv.put(x, y, b[3] if x < CX - 2 else b[2] if x < CX + 7 else b[1])
        cv.put(CX, top - 5, b[4])
        if "cap" in ovn:
            for x in range(CX - 13, CX + 14):
                cv.put(x, top + 5, b[1]); cv.put(x, top + 6, b[0])
        else:
            for x in range(CX - 3, CX + 4):
                cv.put(x, top + 4, (200, 200, 200, 255) if x % 2 else b[1])   # strap at the front
    if "beret" in ovn:
        b = r("beret")
        for y in range(top - 6, top + 3):
            for x in range(CX - 15, CX + 15):
                if inside_ellipse(x, y, CX - 3, top - 1, 14, 4.5):
                    cv.put(x, y, b[3] if y < top - 2 else b[2] if x < CX + 4 else b[1])
        cv.put(CX - 3, top - 6, b[1])
    if "rancher" in ovn or "straw" in ovn:
        b = r("rancher") if "rancher" in ovn else r("straw")
        for y in range(top - 9, top + 3):
            for x in range(CX - 12, CX + 13):
                if abs(x + 0.5 - CX) < 10 - max(0, top - 4 - y) * 0.5:
                    cv.put(x, y, b[3] if x < CX - 2 else b[2] if x < CX + 6 else b[1])
        for x in range(CX - 10, CX + 11):
            cv.put(x, top - 9, b[3] if abs(x - CX) > 2 else b[1])     # crown dent
            cv.put(x, top + 1, b[0])                                   # band
        for y in range(top + 2, top + 6):
            half = 22 - (y - top - 2) * 1.5
            for x in range(int(CX - half), int(CX + half) + 1):
                cv.put(x, y, b[3] if y == top + 2 else b[2] if x < CX else b[1])
    if "chef" in ovn:
        b = r("chef")
        for y in range(top - 12, top + 5):
            for x in range(CX - 13, CX + 14):
                if inside_ellipse(x, y, CX, top - 6, 12, 8) or (y > top - 2 and abs(x - CX) < 11):
                    cv.put(x, y, b[4] if x < CX - 4 else b[3] if x < CX + 6 else b[2])
        for x in range(CX - 11, CX + 12):
            cv.put(x, top + 3, b[2])
    if "kerchief" in ovn and look["body"] in ("w", "wc"):
        b = r("kerchief")
        for y in range(top - 5, top + 6):
            for x in range(CX - 15, CX + 16):
                if inside_ellipse(x, y, CX, top + 6, 14.5, 11) and y < top + 6:
                    i = 3 if x < CX else 2
                    if (x + y) % 4 == 0:
                        i = 4                         # dotted print
                    cv.put(x, y, b[i])
        for (x, y) in ((CX + 14, top + 6), (CX + 16, top + 7), (CX + 15, top + 8), (CX + 17, top + 9)):
            cv.put(x, y, b[2])
    if "hood" in ovn:
        b = r("hood")
        for y in range(top - 6, PH):
            for x in range(CX - 20, CX + 21):
                ax = abs(x + 0.5 - CX)
                inner = (hw(min(max(y, top), 41)) + 1.5) if y < 46 else 8
                if inside_ellipse(x, y, CX, top + 12, 18, 22) and (ax > inner or y < top - 1):
                    cv.put(x, y, b[3] if x < CX - 6 else b[2] if x < CX + 8 else b[1])
    if "headband" in ovn:
        b = r("headband")
        for x in range(int(CX - hw(top + 5)) - 1, int(CX + hw(top + 5)) + 2):
            cv.put(x, top + 4, b[3]); cv.put(x, top + 5, b[2])
    if "bow" in ovn:
        b = r("bow")
        bx, by = CX + 9, top - 2
        for (dx, dy) in ((-3, -1), (-3, 0), (-3, 1), (-2, -1), (-2, 0), (-2, 1), (-1, 0), (0, 0), (1, -1), (1, 0), (1, 1), (2, -1), (2, 0), (2, 1)):
            cv.put(bx + dx, by + dy, b[3] if dx < 0 else b[2])
        cv.put(bx - 1, by, b[1]); cv.put(bx, by, b[4])
    if "flower_crown" in ovn:
        b = r("flower_crown")
        for k, x in enumerate(range(CX - 12, CX + 13, 3)):
            y = top + 1 - int(math.sqrt(max(0, 144 - (x - CX) ** 2)) / 4)
            cv.put(x, y, b[4]); cv.put(x + 1, y, b[3]); cv.put(x, y + 1, (90, 150, 70, 255))
    if "headphones" in ovn:
        b = r("headphones")
        for x in range(CX - 15, CX + 16):
            y = top - 3 + int(((x - CX) / 15.0) ** 2 * 9)
            cv.put(x, y, b[3]); cv.put(x, y + 1, b[1])
        for s in (-1, 1):
            for y in range(eye_y - 3, eye_y + 5):
                for k in range(4):
                    cv.put(CX + s * (int(hw(eye_y)) + 1 + k), y, b[3] if k < 2 else b[2])
    if "goggles" in ovn:
        b = r("goggles")
        gy = top + 4
        for s in (-1, 1):
            for dx in range(-3, 4):
                for dy in range(-2, 3):
                    if dx * dx + dy * dy <= 8:
                        cv.put(CX + s * 6 + dx, gy + dy, (150, 190, 210, 255) if dx * dx + dy * dy < 4 else (180, 140, 70, 255))
        for x in range(CX - 13, CX + 14):
            if abs(x - CX) > 9:
                cv.put(x, gy, (60, 40, 30, 255))
    if "glasses" in ovn or "round_glasses" in ovn:
        b = r("glasses") if "glasses" in ovn else r("round_glasses")
        fr = b[3]
        for s in (-1, 1):
            ex = CX + s * 6
            if "round_glasses" in ovn:
                for a in range(0, 360, 15):
                    x = ex + round(4.2 * math.cos(math.radians(a)))
                    y = eye_y + 1 + round(3.6 * math.sin(math.radians(a)))
                    cv.put(x, y, fr)
            else:
                for dx in range(-4, 5):
                    cv.put(ex + dx, eye_y - 2, fr); cv.put(ex + dx, eye_y + 4, fr)
                for dy in range(-2, 5):
                    cv.put(ex - 4, eye_y + dy, fr); cv.put(ex + 4, eye_y + dy, fr)
            cv.blend(ex - 2, eye_y + 2, (255, 255, 255, 255), 0.35)
        cv.put(CX - 1, eye_y, fr); cv.put(CX, eye_y, fr); cv.put(CX + 1, eye_y, fr)
    if "earrings" in ovn:
        b = r("earrings")
        for s in (-1, 1):
            x = CX + s * (int(hw(eye_y)) + 1)
            cv.put(x, eye_y + 5, b[4]); cv.put(x, eye_y + 6, b[3]); cv.put(x, eye_y + 7, b[3])

# ------------------------------------------------------------------ the whole portrait
def portrait_frame(look, name, frame):
    cv = Canvas()
    kind = look["body"]
    top, chin, hw = face_shape(kind)
    style = look.get("hair", ("bald", None))[0]
    if "hair" in look:
        back, front, hcy, rx, hairline = hair_mask(look, top, chin, hw)
    else:
        back, front, hcy, rx = set(), set(), top + 11, 13
    if back:
        paint_hair(cv, look, back, hcy, rx, "back", style)
    body(cv, look, name)
    top, chin, hw, eye_y, my = head(cv, look, name, frame)
    beard(cv, look, chin, hw, my)
    if front:
        paint_hair(cv, look, front, hcy, rx, "front", style)
    headwear(cv, look, top, hw, eye_y, hcy)
    return selout(cv.im)

def portrait_sheet(look, name):
    """4 frames: calm, blink, talking, and calm with the chest a pixel lower
    (the breathing follow-through; the same as calm unless the body is 'wc')."""
    sheet = new(PW * 4, PH)
    for f in range(3):
        sheet.alpha_composite(portrait_frame(look, name, f), (f * PW, 0))
    f3 = portrait_frame(look, name, 0)
    if look["body"] == "wc":
        band = f3.crop((CX - 18, 52, CX + 19, PH - 1))
        f3.paste(band, (CX - 18, 53))
    sheet.alpha_composite(f3, (3 * PW, 0))
    return sheet

def all_portraits():
    import cast
    out = {}
    for n, what, look in cast.CAST:
        if n.startswith("npc_") or n.startswith("player_"):
            out["portrait_" + n.split("_", 1)[1] if n.startswith("npc_") else "portrait_" + n] = (
                portrait_sheet(look, n), "chat portrait: " + what, "4 frames of 56 x 72 (calm, blink, talking, breath follow-through), drawn 3x")
    return out

if __name__ == "__main__":
    import sys
    from PIL import Image
    import cast
    want = sys.argv[1].split(",") if len(sys.argv) > 1 else None
    looks = [(n, l) for n, w, l in cast.CAST if (n.startswith("npc_") or n.startswith("player_")) and (not want or n in want)]
    cols = 8
    rows = (len(looks) + cols - 1) // cols
    c = Image.new("RGBA", (cols * (PW + 4), rows * (PH + 4)), (58, 44, 36, 255))
    for i, (n, l) in enumerate(looks):
        c.alpha_composite(portrait_frame(l, n, 0), ((i % cols) * (PW + 4) + 2, (i // cols) * (PH + 4) + 2))
    c.resize((c.width * 3, c.height * 3), Image.NEAREST).save("/tmp/portraits_x3.png")
