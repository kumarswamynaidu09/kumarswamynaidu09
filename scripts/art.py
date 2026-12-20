"""Drawing kit: palette, brush lettering, halftones, skylines, the emblem and Loop, the original hero."""
import math, pathlib, random

INK, RED, MAG, CYAN, PURPLE, IVORY = "#0D0D15", "#FF1744", "#E6007E", "#00C8FF", "#29163F", "#F4DFC8"
SANS = "'Segoe UI',-apple-system,BlinkMacSystemFont,Helvetica,Arial,sans-serif"
f = lambda v: f"{v:.1f}".rstrip("0").rstrip(".").replace("-0", "0") if abs(v) < .05 else f"{v:.1f}".rstrip("0").rstrip(".")

ROOT = pathlib.Path(__file__).resolve().parent.parent

def save(name, w, h, body, label, style=""):
    path = ROOT / "assets" / name; path.parent.mkdir(parents=True, exist_ok=True)
    s = (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" role="img" aria-label="{esc(label)}">'
         f'<title>{esc(label)}</title>' + (f"<style>{style}</style>" if style else "") + body + "</svg>\n")
    path.write_text(s, encoding="utf-8", newline="\n"); print(f"{name:34}{len(s)/1024:7.0f} KB")

def text(x, y, s, size=16, fill=IVORY, weight=500, anchor="start", extra=""):
    return f'<text x="{x}" y="{y}" font-family="{SANS}" font-size="{size}" font-weight="{weight}" fill="{fill}" text-anchor="{anchor}" {extra}>{esc(s)}</text>'

def misprint(d, fill, dx=3, glitch=False):
    """Lettering with cyan and magenta plates slightly out of register."""
    a, b = (' class="g1"', ' class="g2"') if glitch else ("", "")
    return (f'<g transform="translate({-dx} {dx*.5})"><path{a} d="{d}" fill="{CYAN}" opacity=".85"/></g>'
            f'<g transform="translate({dx} {-dx*.4})"><path{b} d="{d}" fill="{MAG}" opacity=".9"/></g><path d="{d}" fill="{fill}"/>')

def esc(s): return s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;").replace('"', "&quot;")
def poly(pts): return "M" + "L".join(f"{f(x)} {f(y)}" for x, y in pts) + "Z"

def spline(pts, n=10):
    if len(pts) < 3: n = max(n, 8)
    P = [pts[0]] + list(pts) + [pts[-1]]
    out = []
    for i in range(1, len(P) - 2):
        a, b, c, d = P[i-1:i+3]
        for k in range(n):
            t = k / n
            out.append(tuple(.5 * (2*b[j] + (c[j]-a[j])*t + (2*a[j]-5*b[j]+4*c[j]-d[j])*t*t
                                   + (3*b[j]-a[j]-3*c[j]+d[j])*t**3) for j in (0, 1)))
    return out + [pts[-1]]

def resample(pts, step):
    out, carry = [pts[0]], 0
    for (x0, y0), (x1, y1) in zip(pts, pts[1:]):
        d = math.hypot(x1-x0, y1-y0)
        s = step - carry
        while s <= d:
            out.append((x0+(x1-x0)*s/d, y0+(y1-y0)*s/d)); s += step
        carry = d - (s - step)
    if math.dist(out[-1], pts[-1]) > step * .3: out.append(pts[-1])
    return out

def normals(p):
    out = []
    for i in range(len(p)):
        a, b = p[max(0, i-1)], p[min(len(p)-1, i+1)]
        d = math.dist(a, b) or 1
        out.append((-(b[1]-a[1])/d, (b[0]-a[0])/d))
    return out

# ---------- brush lettering: every glyph is a set of strokes painted with a rough chisel brush ----------
G = {  # width, strokes; "~" marks a curved stroke
 "A": (.72, [[(0,1.03),(.4,-.03)], [(.36,.0),(.7,1.05)], [(.08,.68),(.74,.6)]]),
 "B": (.62, [[(.1,-.02),(.06,1.03)], ["~",(.0,.02),(.5,.08),(.5,.36),(.1,.48)], ["~",(.1,.48),(.62,.58),(.56,.92),(.0,1.0)]]),
 "C": (.62, [["~",(.64,.14),(.36,-.02),(.06,.3),(.06,.76),(.32,1.02),(.66,.86)]]),
 "D": (.66, [[(.1,-.02),(.06,1.03)], ["~",(-.02,.02),(.46,.08),(.64,.48),(.44,.9),(-.02,1.0)]]),
 "E": (.56, [[(.1,.0),(.06,1.0)], [(.02,.04),(.6,-.02)], [(.08,.5),(.5,.45)], [(.0,.98),(.6,.93)]]),
 "G": (.66, [["~",(.62,.12),(.34,-.02),(.06,.3),(.06,.76),(.34,1.02),(.6,.84)], [(.62,.5),(.6,1.04)], [(.34,.56),(.72,.5)]]),
 "H": (.66, [[(.08,-.03),(.05,1.04)], [(.6,-.04),(.57,1.02)], [(.04,.54),(.62,.46)]]),
 "I": (.2, [[(.11,-.03),(.07,1.03)]]),
 "J": (.5, [["~",(.46,-.02),(.45,.6),(.3,1.0),(.0,.84)], [(.18,.02),(.66,-.04)]]),
 "K": (.62, [[(.09,-.03),(.05,1.04)], [(.6,-.02),(.08,.58)], [(.2,.46),(.66,1.04)]]),
 "L": (.52, [[(.1,-.04),(.05,1.0)], [(.0,.98),(.58,.92)]]),
 "N": (.66, [[(.05,1.04),(.09,-.03)], [(.06,.0),(.58,1.0)], [(.57,1.02),(.62,-.06)]]),
 "O": (.68, [["~",(.4,.0),(.1,.2),(.03,.6),(.22,.98),(.5,.9),(.66,.5),(.56,.1),(.3,.0)]]),
 "P": (.6, [[(.1,-.02),(.05,1.05)], ["~",(.0,.02),(.52,.06),(.56,.4),(.08,.58)]]),
 "R": (.64, [[(.1,-.02),(.05,1.04)], ["~",(.0,.02),(.5,.05),(.54,.36),(.08,.52)], [(.2,.5),(.66,1.05)]]),
 "S": (.58, [["~",(.58,.1),(.28,-.02),(.06,.22),(.26,.46),(.52,.64),(.46,.94),(.2,1.02),(-.02,.88)]]),
 "T": (.6, [[(-.02,.05),(.66,-.04)], [(.33,.0),(.28,1.05)]]),
 "U": (.66, [["~",(.07,-.04),(.05,.55),(.16,.94),(.4,.98),(.57,.6),(.61,-.04)]]),
 "V": (.66, [[(.0,-.04),(.32,1.04)], [(.3,1.02),(.7,-.06)]]),
 "W": (.92, [[(.0,-.03),(.2,1.03)], [(.2,1.0),(.46,.2)], [(.45,.22),(.66,1.02)], [(.65,1.0),(.94,-.06)]]),
 "Y": (.62, [[(.0,-.03),(.32,.5)], [(.66,-.06),(.2,1.06)]]),
 "F": (.54, [[(.1,.0),(.05,1.05)], [(.02,.04),(.6,-.02)], [(.08,.5),(.48,.45)]]),
 "M": (.86, [[(.02,1.04),(.12,-.03)], [(.11,.0),(.42,.72)], [(.41,.72),(.78,-.04)], [(.76,-.02),(.8,1.04)]]),
 "0": (.6, [["~",(.36,.0),(.08,.2),(.03,.6),(.2,.98),(.44,.9),(.58,.5),(.5,.1),(.26,.0)]]),
 "1": (.34, [[(.02,.2),(.26,-.02)], [(.25,-.03),(.21,1.04)]]),
 "2": (.58, [["~",(.04,.2),(.28,-.02),(.52,.2),(.36,.56),(.02,.98)], [(.0,.98),(.6,.94)]]),
 "3": (.56, [["~",(.04,.08),(.34,-.02),(.5,.22),(.2,.46)], ["~",(.2,.46),(.56,.62),(.44,.96),(.0,.94)]]),
 "4": (.6, [[(.36,-.03),(.02,.66)], [(.0,.66),(.62,.6)], [(.44,.3),(.4,1.05)]]),
 "5": (.56, [[(.54,.0),(.1,.04)], [(.12,.02),(.07,.46)], ["~",(.06,.46),(.48,.46),(.5,.84),(.24,1.02),(-.02,.9)]]),
 "6": (.58, [["~",(.46,-.02),(.14,.3),(.04,.74),(.26,1.02),(.52,.8),(.42,.5),(.1,.62)]]),
 "7": (.54, [[(.0,.04),(.56,-.01)], [(.55,.0),(.16,1.05)]]),
 "8": (.58, [["~",(.5,.12),(.24,-.02),(.1,.24),(.46,.6),(.4,.96),(.1,.96),(.06,.66),(.44,.36),(.5,.1)]]),
 "9": (.56, [["~",(.5,.4),(.18,.52),(.06,.22),(.3,-.02),(.52,.16),(.48,.6),(.2,1.04)]]),
 ".": (.2, [[(.04,.96),(.14,1.0)]]), " ": (.34, []),
}

def brush(pts, w, rng, taper=.55, dry=True):
    """One brush stroke as a path: rough edges, chisel angle, split bristles toward the end."""
    p = resample(pts, max(w * .28, 1.2)); n = normals(p); L, R = [], []
    m = len(p) - 1 or 1
    for i, ((x, y), (nx, ny)) in enumerate(zip(p, n)):
        t = i / m
        ww = w * (.86 + .22*math.sin(min(t*2.4, 1)*math.pi/2) - (1-taper)*max(0, t-.6)*1.4) * (.8 + .28*abs(nx*.8+ny*.6))
        L.append((x+nx*ww*(.5+rng.uniform(-.05, .05)), y+ny*ww*(.5+rng.uniform(-.05, .05))))
        R.append((x-nx*ww*(.5+rng.uniform(-.05, .05)), y-ny*ww*(.5+rng.uniform(-.05, .05))))
    (ex, ey), (nx, ny) = p[-1], n[-1]; tx, ty = ny, -nx
    end = [(ex+nx*w*k+tx*w*rng.uniform(-.1, .42), ey+ny*w*k+ty*w*rng.uniform(-.1, .42)) for k in (.26, .12, 0, -.12, -.26)]
    d = poly(L + end + R[::-1])
    if dry and len(p) > 9:
        for _ in range(rng.choice([1, 2, 3])):  # gaps left by dry bristles (opposite winding = hole)
            a = rng.randint(int(m*.35), int(m*.7)); b = min(m, a + rng.randint(3, 7)); o = rng.uniform(-.28, .28)*w
            mid = [(p[i][0]+n[i][0]*o, p[i][1]+n[i][1]*o) for i in range(a, b+1)]; g = w*rng.uniform(.018, .045)
            d += poly([(x-n[a+i][0]*g, y-n[a+i][1]*g) for i, (x, y) in enumerate(mid)] +
                      [(x+n[a+i][0]*g, y+n[a+i][1]*g) for i, (x, y) in reversed(list(enumerate(mid)))])
    return d

def letter(text, size, weight=.17, seed=1, slant=-.16, track=.16, bounce=.035):
    """Returns (path data, width). Origin is the top left of the text."""
    rng, x, d = random.Random(seed), 0, ""
    for ch in text:
        w, strokes = G[ch]; dy = rng.uniform(-bounce, bounce)*size; k = 1 + rng.uniform(-.04, .05)
        for s in strokes:
            curve = s[0] == "~"; pts = s[1:] if curve else s
            pts = [(x + (px + slant*(py-1))*size, py*size*k + dy) for px, py in pts]
            d += brush(spline(pts) if curve else pts, weight*size, rng)
        x += (w + track) * size
    return d, x - track*size

def splat(cx, cy, r, rng, n=14):
    d = ""
    for _ in range(n):
        a, q = rng.uniform(0, 6.28), rng.uniform(.2, 1)**.6*r; s = rng.uniform(.02, .085)*r*(1.3-q/r)
        d += poly([(cx+math.cos(a)*q+math.cos(b)*s*rng.uniform(.8, 1.2), cy+math.sin(a)*q+math.sin(b)*s*rng.uniform(.8, 1.2)) for b in [i*.9 for i in range(7)]])
    return d

# ---------- halftones: round-capped zero-length strokes, grouped by size, which keeps files small ----------
def halftone(x0, y0, x1, y1, pitch, fn, color, opacity=1, angle=.4):
    levels = {}
    cx, cy, r = (x0+x1)/2, (y0+y1)/2, math.hypot(x1-x0, y1-y0)/2
    n = int(r/pitch)+1; c, s = math.cos(angle), math.sin(angle)
    for i in range(-n, n+1):
        for j in range(-n, n+1):
            x, y = cx+(i*c-j*s)*pitch, cy+(i*s+j*c)*pitch
            if x0 <= x <= x1 and y0 <= y <= y1:
                v = round(max(0, min(1, fn(x, y)))*9)
                if v: levels.setdefault(v, []).append(f"M{x:.0f} {y:.0f}h0")
    return f'<g stroke="{color}" stroke-linecap="round" opacity="{opacity}">' + "".join(
        f'<path stroke-width="{f(v/9*pitch*1.15)}" d="{"".join(d)}"/>' for v, d in sorted(levels.items())) + "</g>"

# ---------- city ----------
def skyline(x0, x1, base, hmin, hmax, rng, wmin=26, wmax=64, towers=.3):
    """Returns (silhouette path, lit window path)."""
    x, d, win = x0, "", ""
    while x < x1:
        w, h = rng.randint(wmin, wmax), rng.uniform(hmin, hmax); t = base - h
        d += f"M{x} {base}V{f(t)}"
        k = rng.random()
        if k < .25: d += f"h{f(w*.2)}v-{f(h*.1)}h{f(w*.6)}v{f(h*.1)}H{x+w}"
        elif k < .4: d += f"L{f(x+w*.5)} {f(t-w*.5)}V{f(t-w*1.1)}h2V{f(t-w*.5)}L{x+w} {f(t)}"
        else: d += f"H{x+w}"
        d += f"V{base}Z"
        if k > 1-towers and w > 30:  # rooftop water tank
            q = x+w*.3
            d += f"M{f(q)} {f(t)}v-9h-2v-13l9-7 9 7v13h-2v9h-2v-9h-10v9Z"
        for wy in range(int(t+9), int(base-5), 11):
            for wx in range(x+6, x+w-7, 9):
                if rng.random() < .2: win += f"M{wx} {wy}h4v5h-4Z"
        x += w + rng.choice([0, 0, 1, 5])
    return d, win

def web(cx, cy, r, a0, a1, spokes=6, rings=5, rng=None):
    rng = rng or random.Random(3); A = [a0+(a1-a0)*i/(spokes-1) for i in range(spokes)]; R = [r*rng.uniform(.8, 1.08) for _ in A]
    d = "".join(f"M{f(cx)} {f(cy)}L{f(cx+math.cos(a)*q)} {f(cy+math.sin(a)*q)}" for a, q in zip(A, R))
    for k in range(1, rings+1):
        z = (k/rings)**1.25*.92
        P = [(cx+math.cos(a)*q*z, cy+math.sin(a)*q*z) for a, q in zip(A, R)]
        d += f"M{f(P[0][0])} {f(P[0][1])}" + "".join(
            f"Q{f((a[0]+b[0])/2*.86+cx*.14)} {f((a[1]+b[1])/2*.86+cy*.14)} {f(b[0])} {f(b[1])}" for a, b in zip(P, P[1:]))
    return d

# ---------- emblem: an angular spider with chevron legs and a code-bracket back ----------
LEGS = [[(1.2,4.6),(4.6,3.6),(7.4,.3)], [(1.6,5.8),(6.6,5.6),(11.4,2.6)],
        [(1.6,7.2),(6.6,8),(11.4,11)], [(1.2,8.4),(4.6,10),(7.4,13.3)]]
BODY = [(0,1.9),(1.7,3.6),(1.1,5),(2.9,7.4),(0,12.9)]

def emblem_cells():
    """Half-size pixels (col, row, kind) on a 26 x 14 grid centred on col 13."""
    def seg(p, a, b):
        t = max(0, min(1, ((p[0]-a[0])*(b[0]-a[0])+(p[1]-a[1])*(b[1]-a[1]))/math.dist(a, b)**2))
        return math.hypot(p[0]-a[0]-t*(b[0]-a[0]), p[1]-a[1]-t*(b[1]-a[1]))
    cells = []
    for r in range(14):
        for c in range(13):
            p = (c+.5, r+.5); inside = False
            for a, b in zip(BODY, BODY[1:]):
                if min(a[1], b[1]) <= p[1] < max(a[1], b[1]):
                    inside = p[0] <= a[0]+(b[0]-a[0])*(p[1]-a[1])/(b[1]-a[1]) + .35
            leg = any(seg(p, a, b) < .62 for l in LEGS for a, b in zip(l, l[1:]))
            if inside or leg:
                eye = r in (7, 8) and c == 1 or r in (6, 9) and c == 0
                for s in (12-c, 13+c): cells.append((s, r, "eye" if eye else "body" if inside else "leg"))
    return cells

def emblem(s, color=RED, w=1.15):
    legs = "".join("M" + "L".join(f"{f(k*x*s)} {f((y-7)*s)}" for x, y in l) for l in LEGS for k in (1, -1))
    B = [(x*s, (y-7)*s) for x, y in BODY] + [(-x*s, (y-7)*s) for x, y in BODY[-2:0:-1]]
    return (f'<path d="{legs}" fill="none" stroke="{color}" stroke-width="{f(w*s)}" stroke-linejoin="miter"/><path d="{poly(B)}" fill="{color}"/>'
            f'<path d="M{f(-.3*s)} {f(-.7*s)}L{f(-1.4*s)} {f(.6*s)}L{f(-.3*s)} {f(1.9*s)}M{f(.3*s)} {f(-.7*s)}L{f(1.4*s)} {f(.6*s)}L{f(.3*s)} {f(1.9*s)}" fill="none" stroke="{INK}" stroke-width="{f(.45*s)}"/>')

# ---------- Loop: hooded courier-coder. Every pose shares one rig, so sprite and hero are the same person ----------
HOOD, HOOD_S, PANT, PANT_S, GLOVE, SHOE, SCARF, SCARF_S = IVORY, "#B98CA8", "#4A2A78", "#29163F", CYAN, RED, MAG, "#8F0A5C"
# joints: s=shoulder h=hip k=head centre; arms/legs = [mid, end]; far limbs draw behind. tilt = head angle, feet = shoe angles
POSES = {
 "swing": dict(s=(0,-8), h=(-9,17), k=(6,-21), near=[(6,-27),(0,-46)], far=[(13,0),(25,-7)], nl=[(6,26),(-8,40)], fl=[(-18,32),(-34,41)], feet=(35,60), tilt=8, scarf=[(-2,-12),(-18,-17),(-30,-8),(-47,-14)]),
 "kick":  dict(s=(0,-8), h=(2,18), k=(5,-22), near=[(5,-28),(0,-46)], far=[(-12,0),(-20,10)], nl=[(18,20),(34,12)], fl=[(17,29),(31,30)], feet=(-38,-15), tilt=-6, scarf=[(-2,-12),(-17,-10),(-28,0),(-42,0)]),
 "tuck":  dict(s=(-4,-8), h=(-7,12), k=(7,-16), near=[(7,4),(16,11)], far=[(10,0),(19,6)], nl=[(15,2),(6,20)], fl=[(17,-2),(11,17)], feet=(50,40), tilt=28, scarf=[(-5,-12),(-18,-18),(-27,-10),(-38,-17)]),
 "fall":  dict(s=(0,-7), h=(-5,16), k=(5,-21), near=[(-15,-16),(-25,-28)], far=[(15,-13),(29,-22)], nl=[(8,28),(-3,42)], fl=[(-17,25),(-31,33)], feet=(40,55), tilt=0, scarf=[(-2,-12),(-13,-24),(-10,-36),(-21,-48)]),
 "hang":  dict(s=(0,-8), h=(-1,18), k=(6,-21), near=[(4,-28),(0,-46)], far=[(15,-4),(30,-9)], nl=[(6,34),(-2,48)], fl=[(-6,33),(-12,47)], feet=(38,48), tilt=-4, scarf=[(-2,-12),(-14,-6),(-18,8),(-25,17)]),
}

def tube(joints, widths, n=9):
    """Tapered limb. Returns (outline, shaded underside)."""
    p = spline(joints, n); N = normals(p); m = len(p)-1; k = len(widths)-1; W = []
    for i in range(m+1):
        q = i/m*k; a = min(int(q), k-1); W.append(widths[a]+(widths[a+1]-widths[a])*(q-a))
    e = lambda q: [(x+nx*w*q, y+ny*w*q) for (x, y), (nx, ny), w in zip(p, N, W)]
    (x, y), (nx, ny), w = p[-1], N[-1], W[-1]
    cap = [(x+nx*w*c+ny*w*s*.7, y+ny*w*c-nx*w*s*.7) for c, s in ((.7,.7),(0,1),(-.7,.7))]
    (x, y), (nx, ny), w = p[0], N[0], W[0]
    cap0 = [(x-nx*w*c-ny*w*s*.7, y-ny*w*c+nx*w*s*.7) for c, s in ((.7,.7),(0,1),(-.7,.7))]
    low = e(1) if N[m//2][1] > 0 else e(-1); mid = e(.2) if N[m//2][1] > 0 else e(-.2)
    return poly(e(1)+cap+e(-1)[::-1]+cap0), poly(low+mid[::-1])

def loop(pose, ink=2.2, detail=False, shade=None):
    """Draw Loop at about 100 units tall, hand at (0,-46) in swinging poses. Returns SVG markup."""
    P = POSES[pose] if isinstance(pose, str) else pose; parts, deco = [], []
    def add(d, fill, sh=None, shfill=None, t=""): parts.append((d, fill, sh, shfill, t))
    def arm(j, far):
        dx, dy = j[1][0]-j[0][0], j[1][1]-j[0][1]; q = math.hypot(dx, dy); u = (dx/q, dy/q)
        wrist = (j[1][0]-u[0]*4, j[1][1]-u[1]*4)
        hand(j[1], u, j is P["far"] and P.get("open"))
        o, s = tube([P["s"], j[0], wrist], [5.6, 5, 4.4]); add(o, HOOD_S if far else HOOD, s, HOOD_S)
        n = (-u[1], u[0])
        add(poly([(wrist[0]+n[0]*a+u[0]*b, wrist[1]+n[1]*a+u[1]*b) for a, b in ((4.6,-1.4),(4.6,1.6),(-4.6,1.6),(-4.6,-1.4))]), RED)
    def hand(c, u, spread):
        n = (-u[1], u[0])
        if spread:
            for a, l in ((-1.0, 6.5), (-.38, 10), (0, 11), (.36, 10), (.95, 7)):
                v = (u[0]*math.cos(a)+n[0]*math.sin(a), u[1]*math.cos(a)+n[1]*math.sin(a))
                o, s = tube([c, (c[0]+v[0]*l*.55+u[0], c[1]+v[1]*l*.55+u[1]), (c[0]+v[0]*l, c[1]+v[1]*l)], [2, 1.8, 1.4], 4); add(o, GLOVE)
        o, _ = tube([(c[0]-u[0]*3, c[1]-u[1]*3), c, (c[0]+u[0]*2, c[1]+u[1]*2)], [3.6, 4.2, 3.6], 4); add(o, GLOVE)
    def leg(j, ang, far):
        t = f' transform="translate({f(j[1][0])} {f(j[1][1])}) rotate({ang})"'
        add("M-5-5L3-5C5-1 12-1 13 3V4H-6Z", SHOE if not far else "#B3123A", None, None, t)
        add("M-6.5 3.5H13.5L12.5 6.5H-6Z", IVORY, None, None, t)
        o, s = tube([P["h"], j[0], j[1]], [7, 6, 4.2]); add(o, PANT_S if far else PANT, s, PANT_S)
        if not far: deco.append(("M"+"L".join(f"{f(x)} {f(y)}" for x, y in spline([P["h"], j[0], j[1]], 6)[3:-2]), CYAN, 1.3))
    for off, c in ((3.4, SCARF_S), (0, SCARF)):
        o, s = tube([(x*(1-.06*off), y+off*i*.9) for i, (x, y) in enumerate(P["scarf"])], [2.6, 3.4, 3.2, 1.2], 7); add(o, c)
    arm(P["far"], True); leg(P["fl"], P["feet"][1], True)
    s, h = P["s"], P["h"]; dx, dy = h[0]-s[0], h[1]-s[1]; q = math.hypot(dx, dy); u = (dx/q, dy/q); n = (-u[1], u[0])
    at = lambda a, b: (h[0]+u[0]*a+n[0]*b, h[1]+u[1]*a+n[1]*b)
    leg(P["nl"], P["feet"][0], False)
    o, sh = tube([(s[0]-u[0]*1, s[1]-u[1]*1), ((s[0]+h[0])/2, (s[1]+h[1])/2), at(-1, 0)], [8.4, 9.2, 9]); add(o, HOOD, sh, HOOD_S)
    add(poly([at(1, 9), at(4.6, 8.4), at(4.6, -8.4), at(1, -9)]), RED)
    add(poly([at(-9, 6), at(-8, 15), at(4, 16), at(5, 6.5)]), "#172D55")           # courier bag
    add(poly([at(-9, 6), at(-8, 15), at(-3, 15.5), at(-3.5, 6)]), CYAN)
    a, b = (s[0]+n[0]*-6, s[1]+n[1]*-6), at(-6, 7); deco.append((f"M{f(a[0])} {f(a[1])}L{f(b[0])} {f(b[1])}", INK, 2))
    o, _ = tube([(s[0]-n[0]*-7, s[1]-n[1]*-7-5), (s[0]+1, s[1]-3), (s[0]+n[0]*-8, s[1]+n[1]*-8-4)], [3, 4, 3], 5); add(o, SCARF)
    t = f' transform="translate({f(P["k"][0])} {f(P["k"][1])}) rotate({P["tilt"]})"'
    add("M-10 9L-18-7C-13-17-6-18 0-17C10-17 14-9 12.5 0C12 8 6 13 0 13C-5 13-8 12-10 9Z", HOOD,
        "M-10 9L-18-7C-12-4-8 4 3 10L0 13C-5 13-8 12-10 9Z", HOOD_S, t)
    if P.get("front"): deco += P["front"]
    head = (f'<g{t}><path d="M3-12.5C11-11 13.5-5 12.5 1C11.5 8 7 11.5 3 10.5C-2.5 6-2.5-6 3-12.5Z" fill="#1B1230" stroke="{INK}" stroke-width="{f(ink*.5)}"/>'
            f'<path d="M-.5-6L14.5-7L14 .5L.5 2Z" fill="{CYAN}" stroke="{INK}" stroke-width="{f(ink*.45)}"/><path d="M3-4.5L9-5M3.2-2.5L6-2.7" stroke="#fff" stroke-width="1"/>'
            f'<path d="M5.5 6.5Q8 8 10.5 5" stroke="{IVORY}" stroke-width="1.1" fill="none"/>'
            f'<path d="M-6-1C-9-12 0-18 5-16" fill="none" stroke="{INK}" stroke-width="2.2"/><circle cx="-5" cy="0" r="5" fill="{RED}" stroke="{INK}" stroke-width="{f(ink*.6)}"/><circle cx="-5" cy="0" r="2" fill="{IVORY}"/></g>')
    back = "".join(f'<path d="{d}"{t}/>' for d, _, _, _, t in parts)
    body = ""
    for d, c, sh, sc, t in parts:
        body += f'<path d="{d}"{t} fill="{c}" stroke="{INK}" stroke-width="{f(ink*.55)}" stroke-linejoin="round"/>'
        if sh: body += f'<path d="{sh}"{t} fill="{shade or sc}"/>' if not shade else f'<path d="{sh}"{t} fill="{sc}" opacity=".55"/><path d="{sh}"{t} fill="{shade}"/>'
    lines = "".join(f'<path d="{d}" fill="none" stroke="{c}" stroke-width="{w}" stroke-linecap="round"/>' for d, c, w in deco)
    # near arm goes on top of everything
    save = len(parts); arm(P["near"], False); top = ""
    for d, c, sh, sc, t in parts[save:]:
        top += f'<path d="{d}"{t} fill="{c}" stroke="{INK}" stroke-width="{f(ink*.55)}" stroke-linejoin="round"/>'
        if sh: top += f'<path d="{sh}"{t} fill="{sc}" opacity="{".55" if shade else 1}"/>' + (f'<path d="{sh}"{t} fill="{shade}"/>' if shade else "")
        back += f'<path d="{d}"{t}/>'
    if P['near'][1][1] < P['s'][1]: body += top; top = ""  # a raised arm goes behind the head, so the face stays visible
    misreg = "".join(f'<g transform="translate({x} {y})" fill="{c}" stroke="{c}" stroke-width="{f(ink)}">{back}</g>' for x, y, c in ((-1.8, .8, CYAN), (1.8, -.6, RED))) if detail else ""
    return f'{misreg}<g fill="{INK}" stroke="{INK}" stroke-width="{f(ink*1.7)}" stroke-linejoin="round">{back}</g>{body}{lines}{head}{top}'
