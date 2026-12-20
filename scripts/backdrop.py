"""One tall comic backdrop, 1040 units wide. Each README image paints its own slice, so stacked images read as one page."""
import math, random
from art import *

W = 1040
# section: (top, height) on the shared page
ROWS = {}
_y = 0
for _n, _h in (("hero", 424), ("intro", 142), ("links", 84), ("verse", 350), ("heading", 176), ("cards1", 212), ("cards2", 212), ("cards3", 212), ("stats", 216), ("footer", 325)):
    ROWS[_n] = (_y, _h); _y += _h
PAGE = _y
VIOLET, BLUE, WINE = "#7A1FA8", "#0B4F86", "#B30A55"

def streaks(cx, cy, sx, sy, color, n, seed, opacity=.8, angle=-.95, length=(70, 230), width=(2, 17)):
    """A burst of slanted dry-brush paint marks."""
    rng = random.Random(seed); d = ""; y0 = y1 = cy
    for _ in range(n):
        x, y, l, w = cx+rng.gauss(0, sx), cy+rng.gauss(0, sy), rng.uniform(*length), rng.uniform(*width)*rng.random()**.6
        a = angle+rng.uniform(-.05, .05); u = (math.cos(a), math.sin(a)); top, low = [], []
        for k in range(8):
            t = k/7; ww = w*(.35+.65*math.sin(math.pi*min(1, t*1.15+.08)))*rng.uniform(.65, 1.15)
            px, py = x+u[0]*l*(t-.5), y+u[1]*l*(t-.5)
            top.append((px-u[1]*ww/2, py+u[0]*ww/2)); low.append((px+u[1]*ww/2, py-u[0]*ww/2))
        d += poly(top+low[::-1]); y0, y1 = min(y0, y-l/2-w), max(y1, y+l/2+w)
    return y0, y1, f'<path d="{d}" fill="{color}" opacity="{opacity}"/>'

def dots(x0, y0, x1, y1, pitch, fn, color, opacity):
    return y0, y1, halftone(x0, y0, x1, y1, pitch, fn, color, opacity)

def blob(cx, cy, rx, ry, k=1): return lambda x, y: k*(1-math.hypot((x-cx)/rx, (y-cy)/ry))

def build():
    L = []; rng = random.Random(77)
    top = lambda n: ROWS[n][0]
    i, v, h, c, s, ft = (top(n) for n in ("intro", "verse", "heading", "cards1", "stats", "footer"))
    # colour fields
    for x, y, rx, ry, col, o in ((330, 10, 260, 110, BLUE, .75), (860, 10, 240, 130, BLUE, .8), (560, 0, 190, 90, MAG, .55), (0, i-40, 170, 230, MAG, .6), (W, i-10, 160, 210, VIOLET, .8),
                                 (30, h+40, 330, 190, MAG, .65), (W, h+60, 360, 190, MAG, .6), (520, h+170, 300, 110, BLUE, .7), (0, c+330, 150, 260, VIOLET, .75), (W, c+250, 150, 270, WINE, .7),
                                 (0, s+90, 190, 170, WINE, .7), (W, s+110, 240, 190, BLUE, .75), (520, s+10, 330, 100, VIOLET, .6)):
        L.append(dots(max(0, x-rx), max(0, int(y-ry)), min(W, x+rx), int(y+ry), 9, blob(x, y, rx, ry, 1.15), col, o))
    # paint
    for k, (x, y, sx, sy, col, n, o) in enumerate((
        (440, 20, 60, 22, VIOLET, 22, .8), (520, 14, 34, 18, MAG, 18, .85), (585, 22, 28, 16, RED, 12, .8), (320, 20, 60, 20, "#1C2C63", 18, .8), (880, 30, 60, 24, CYAN, 14, .55), (965, 36, 44, 26, MAG, 22, .85),
        (4, 250, 10, 90, RED, 20, .75), (W-2, 240, 9, 100, MAG, 22, .8), (20, i+20, 50, 60, VIOLET, 26, .7), (6, i+90, 34, 60, MAG, 24, .75), (150, i+60, 24, 40, "#3A1462", 14, .7), (W-40, i+10, 46, 50, VIOLET, 22, .6), (W, i+120, 22, 60, RED, 16, .6),
        (2, v+180, 8, 110, MAG, 22, .7), (W-2, v+190, 8, 110, VIOLET, 24, .85),
        (170, h+50, 70, 40, MAG, 30, .75), (270, h+70, 50, 40, "#21409A", 22, .7), (60, h+20, 50, 34, VIOLET, 24, .8), (820, h+50, 60, 42, RED, 26, .65), (930, h+34, 60, 34, VIOLET, 26, .8), (740, h+80, 40, 40, "#21409A", 18, .7),
        (0, c+110, 14, 90, RED, 22, .7), (W, c+100, 14, 90, CYAN, 18, .5), (520, c+210, 14, 70, VIOLET, 16, .7), (0, c+430, 16, 90, VIOLET, 24, .8), (W, c+440, 16, 90, MAG, 24, .75), (520, c+440, 12, 70, WINE, 14, .7),
        (120, s+6, 80, 16, MAG, 20, .7), (900, s+4, 80, 18, VIOLET, 24, .8), (4, s+130, 12, 60, RED, 16, .7), (W-4, s+130, 12, 60, CYAN, 14, .5), (520, s+206, 260, 12, "#3A1462", 30, .7))):
        L.append(streaks(x, y, sx, sy, col, n, 100+k, o))
    # corner web and a paint-marker crown
    L.append((0, 100, f'<path d="{web(0, 0, 118, 0, 1.571, 5, 4)}" fill="none" stroke="{RED}" stroke-width="2"/>'))
    crown = "".join(brush(p, 4, rng, .7, False) for p in ([(108,30),(114,54)], [(108,30),(122,43)], [(122,43),(130,24)], [(130,24),(137,42)], [(137,42),(152,27)], [(152,27),(148,51)], [(112,58),(149,55)]))
    L.append((15, 65, f'<path d="{crown}" fill="{RED}"/>'))
    # towers beside the intro
    for x0, x1, seed, hi in ((-14, 112, 31, 168), (W-96, W+10, 36, 96)):
        base = v+350; d, win = skyline(x0, x1, v+12, hi*.55, hi, random.Random(seed), 28, 46, .4)
        L.append((i-60, v+12, f'<path d="{d}" fill="#170D2C"/><path d="{win}" fill="{MAG}"/>'))
    L.append((i-10, v-10, f'<g transform="translate({W-40} {i+74}) rotate(14)"><g opacity=".9">{emblem(6, "#C4123F")}</g></g>'))
    # city and bridge behind the projects heading
    d, _ = skyline(-10, W+10, c, 18, 84, random.Random(51), 24, 50); L.append((h, c, f'<path d="{d}" fill="#34104F"/>'))
    d, win = skyline(-10, 330, c, 26, 124, random.Random(57), 34, 62, .45); L.append((h-10, c, f'<path d="{d}" fill="{INK}"/><path d="{win}" fill="#FF5A4A"/>'))
    d, win = skyline(330, 700, c, 8, 30, random.Random(58), 26, 50, .2); L.append((h, c, f'<path d="{d}" fill="{INK}"/>'))
    tx, ty = 890, h+40; deck = c-34
    cab = f"M{tx} {ty}Q{tx-90} {deck-8} {tx-220} {deck}M{tx+18} {ty}Q{tx+80} {deck-20} {W+10} {deck-34}"
    ties = "".join(f"M{tx-k*20} {f(deck-(deck-ty)*(1-k/11)**2)}V{deck}" for k in range(1, 11)) + "".join(f"M{tx+18+k*20} {f(ty+(deck-28-ty)*(1-(1-k/8)**2))}V{deck}" for k in range(1, 8))
    L.append((h, c, f'<path d="M{tx-6} {ty}h30v{c-ty}h-9v-{c-ty-26}h-12v{c-ty-26}h-9ZM660 {deck}H{W}V{deck+9}H660ZM700 {deck}h12V{c}h-12Z" fill="{INK}"/><path d="{cab}{ties}" fill="none" stroke="{INK}" stroke-width="2.4"/>'))
    return L

LAYERS = build()

def slice_(name, x=0, w=W):
    """The backdrop for one section, in that section's own coordinates."""
    y, h = ROWS[name]
    return (f'<rect width="{f(w)}" height="{h}" fill="{INK}"/><g transform="translate({f(-x)} {-y})">' + "".join(s for a, b, s in LAYERS if b > y and a < y+h) + "</g>")
