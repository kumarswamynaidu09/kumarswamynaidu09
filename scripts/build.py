"""Generate every SVG in assets/ from data/profile.json. Standard library only, deterministic output."""
import datetime as dt, json, math, random, textwrap
from art import *
from backdrop import ROWS, slice_
from scenes import hero, footer

DATA = json.loads((ROOT / "data/profile.json").read_text(encoding="utf-8"))
MUTED = "#B9A9C9"

# ------------------------------------------------------------------ the contribution verse
GX, GY, PITCH, CELL = 62, 158, 18, 15   # grid origin, cell spacing, cell size
AY, R, SC = 100, 150, .8                # web anchor height, web anchor to body, sprite scale
D, STEP = 20.0, .05                     # loop length and sample step, seconds
LEVEL = ["#21163A", "#5A1E86", "#A3127F", MAG, RED]

def choreography():
    """Pendulum swings joined by ballistic flights. Returns samples (x, y, rotation, pose, facing) and webs (x, start, end)."""
    A = math.radians(64); lo, hi = .2*math.pi, .8*math.pi
    # sw: anchor x, direction, seconds | fl: flip?, seconds | hang: like sw, but settles | out: exit point, seconds
    plan = [("sw", 60, 1, 1.3), ("fl", 1, .6), ("sw", 350, 1, 1.3), ("fl", 0, .6), ("sw", 640, 1, 1.3), ("fl", 1, .6), ("sw", 930, 1, 1.3), ("out", (1150, 150), .6), ("gap", .5),
            ("sw", 1000, -1, 1.3), ("fl", 1, .6), ("hang", 712, -1, 5.4), ("fl", 1, .75), ("sw", 418, -1, 1.3), ("fl", 0, .6), ("sw", 118, -1, 1.3), ("out", (-100, 130), .65)]
    def at(ax, th): return ax+R*math.sin(th), AY+R*math.cos(th), -math.degrees(th)
    fn = {"sw": lambda ax, d, T, t: at(ax, -d*A*math.cos(lo+(hi-lo)*t/T)),
          "hang": lambda ax, d, T, t: at(ax, -d*A*.81*math.exp(-.85*t)*math.cos(2.6*t))}
    q = lambda seg, t: fn[seg[0]](*seg[1:], t)
    S, webs, t0, turn, face = [], [], 0, 0, 1
    for i, seg in enumerate(plan):
        kind, T = seg[0], seg[-1]; n = round(T/STEP); spin = 0
        if kind in fn:
            face = seg[2]; webs.append((seg[1], t0, t0+T))
        elif kind != "gap":
            a = plan[i-1]; p0, e0 = q(a, a[3]), q(a, a[3]-.01); v0 = [(m-k)/.01 for m, k in zip(p0, e0)]
            if kind == "fl":
                b = plan[i+1]; p1, e1 = q(b, 0), q(b, .01); v1 = [(k-m)/.01 for m, k in zip(p1, e1)]; spin = 360*face*seg[1]
            else: p1, v1 = (*seg[1], p0[2]), (v0[0], 160)
        for k in range(n):
            t, u = k*STEP, k/n
            if kind in fn:
                x, y, r = q(seg, t); pose = "swing" if u < .5 else "kick"
                if kind == "hang": pose = "swing" if t < .6 else "kick" if t < 1.5 else "hang"
            elif kind == "gap": x, y, r, pose = 1150, 150, 0, "fall"
            else:  # Hermite arc that keeps the release velocity, plus a little hang time
                h = lambda j: (2*u**3-3*u*u+1)*p0[j]+(u**3-2*u*u+u)*T*v0[j]+(3*u*u-2*u**3)*p1[j]+(u**3-u*u)*T*v1[j]
                x, y = h(0), h(1) - (22 if spin else 8)*4*u*(1-u)
                r = p0[2]+(p1[2]+spin-p0[2])*u*u*(3-2*u); pose = "tuck" if spin and .14 < u < .82 else "fall"
            S.append((x, y, r+turn, pose, face))
        turn += spin; t0 = round(t0+T, 4)
    assert t0 == D, t0
    return S, webs

def hand(s):
    a = math.radians(s[2]); return s[0]+46*SC*math.sin(a), s[1]-46*SC*math.cos(a)

def anim(attr, values, times=None, discrete=False, kind=None):
    tag, typ = ("animateTransform", f' type="{kind}"') if kind else ("animate", "")
    k = ' keyTimes="' + ";".join(f"{t/D:.4f}".rstrip("0").rstrip(".") for t in times) + '"' if times else ""
    return f'<{tag} attributeName="{attr}"{typ} dur="{D:g}s" repeatCount="indefinite"{k}{" calcMode=" + chr(34) + "discrete" + chr(34) if discrete else ""} values="{";".join(values)}"/>'

def pulse(p):
    """Opacity track from (time, value) points, padded to the full loop."""
    if p[0][0] > 0: p = [(0, p[0][1])] + p
    if p[-1][0] < D: p = p + [(D, p[-1][1])]
    return anim("opacity", [f"{v:g}" for _, v in p], [t for t, _ in p])

def steps(flags):
    """Discrete on/off opacity track from one flag per sample."""
    ks = [0] + [i for i in range(1, len(flags)) if flags[i] != flags[i-1]]
    return anim("opacity", [str(int(flags[i])) for i in ks], [i*STEP for i in ks], True)

def framed(section, w, h, body):
    """Place a 1040-wide panel on its backdrop slice with a thin ivory frame."""
    k = 984/w; y = (ROWS[section][1]-h*k)/2
    return f'{slice_(section)}<g transform="translate(28 {y:.1f}) scale({k:.4f})">{body}<rect x="1" y="1" width="{w-2}" height="{h-2}" rx="14" fill="none" stroke="{IVORY}" stroke-width="1.6" opacity=".8"/></g>'

def contribution_verse(name, moving=True):
    W, H = 1040, 336; S, webs = choreography(); cyc = S + [S[-1]]; weeks = DATA["weeks"]; T = len(S)
    poses = ["swing", "kick", "tuck", "fall", "hang"]
    o = f'<defs><rect id="c" width="{CELL}" height="{CELL}" rx="2.5"/><rect id="h" width="7.8" height="7.8" rx="1"/><clipPath id="v"><rect width="{W}" height="{H}" rx="14"/></clipPath>'
    if moving: o += "".join(f'<g id="{p}">{loop(p, 3)}</g>' for p in poses)
    o += f'</defs><g clip-path="url(#v)"><rect width="{W}" height="{H}" fill="{INK}"/>'
    o += halftone(700, 0, W, 150, 12, lambda x, y: ((x-760)/300)*(1-y/140)*.8, PURPLE) + halftone(0, 230, 260, H, 12, lambda x, y: (1-x/240)*(y-230)/110, PURPLE)
    o += f'<path d="{web(0, 0, 100, 0, 1.571, 5, 4)}" fill="none" stroke="{RED}" stroke-width="1.6" opacity=".85"/>'
    d, w = letter("THE CONTRIBUTION VERSE", 34, .15, 6)
    o += f'<g transform="translate(112 24) rotate(-1.5) scale({470/w:.3f})">{misprint(d, IVORY, 1.3)}</g><path d="{brush([(390,72),(480,69),(590,64)], 5, random.Random(3), .3)}" fill="{RED}"/>'
    o += f'<text x="{W-24}" y="54" text-anchor="end" font-family="{SANS}" font-size="17" fill="{IVORY}"><tspan font-size="27" font-weight="800" fill="#fff">{DATA["total"]:,}</tspan> contributions in the last year</text>'
    # month and weekday labels; a month is labelled at its first full week, like GitHub does
    months = [wk[0][0][:7] for wk in weeks]
    for i, m in enumerate(months):
        if (i == 0 or m != months[i-1]) and months[i:i+3] == [m]*3:
            o += text(GX+i*PITCH, GY-10, dt.date.fromisoformat(m+"-01").strftime("%b"), 14, MUTED)
    for r, n in ((1, "Mon"), (3, "Wed"), (5, "Fri")): o += text(GX-10, GY+r*PITCH+12, n, 14, MUTED, 500, "end")
    # the real data
    grid = [(GX+i*PITCH, GY+d[1]*PITCH, d[3]) for i, wk in enumerate(weeks) for d in wk]
    t_on, t_off = 10.9, 15.4
    o += "<g>" + "".join(f'<use href="#c" x="{x}" y="{y}" fill="{LEVEL[l]}"/>' for x, y, l in grid)
    o += (pulse([(t_on-.5, 1), (t_on+.3, .3), (t_off, .3), (t_off+.8, 1)]) if moving else "") + "</g>"
    o += text(GX, H-18, "One square, one real day. The spider is just passing through.", 14, MUTED)
    o += text(W-166, H-18, "Less", 14, MUTED, 500, "end") + "".join(f'<use href="#c" x="{W-158+i*19}" y="{H-30}" fill="{c}"/>' for i, c in enumerate(LEVEL)) + text(W-24, H-18, "More", 14, MUTED, 500, "end")
    label = f'The Contribution Verse: {DATA["total"]} contributions in the last year'
    if not moving:
        s = S[round(4.1/STEP)]; hx, hy = hand(s)
        o += f'<path d="M{f(hx)} {f(hy)}L640 {AY}" stroke="#fff" stroke-width="1.8"/><g transform="translate({f(s[0])} {f(s[1])}) rotate({f(s[2])}) scale({SC})">{loop("swing", 3)}</g></g>'
        return save(name, W, ROWS["verse"][1], framed("verse", W, H, o), label)
    # cells light up as Loop passes
    for x, y, l in grid:
        q = [math.hypot(s[0]-x-CELL/2, s[1]-y-CELL/2) for s in S]; hits = []
        for j in range(1, T-1):
            t = j*STEP
            if q[j] < 30 and q[j-1] >= q[j] < q[j+1] and not t_on-.8 < t < t_off+.2 and (not hits or t-hits[-1] > 1.4): hits.append(t)
        if hits:
            tr = [p for t in hits for p in ((max(.01, t-.08), 0), (t+.02, 1), (min(D-.01, t+1.2), 0))]
            o += f'<use href="#c" x="{x}" y="{y}" fill="{"#FFD0DC" if l else "#8B35D6"}" opacity="0">{pulse(tr)}</use>'
    # emblem overlay in half-size pixels, growing from the centre
    ex = GX+20*PITCH; rings = {}
    for c, r, kind in emblem_cells(): rings.setdefault(int(math.hypot(c-12.5, (r-6.5)*1.2)/1.35), []).append((c, r, kind))
    em = ""
    for k, px in sorted(rings.items()):
        a, b = t_on+k*.11, t_off+(max(rings)-k)*.05
        em += '<g opacity="0">' + "".join(f'<use href="#h" x="{ex+c*9}" y="{GY+r*9}"' + (f' fill="{IVORY}"/>' if kind == "eye" else "/>") for c, r, kind in px)
        em += pulse([(a, 0), (a+.12, 1), (b, 1), (b+.35, 0)]) + "</g>"
    jit = [0, 13.1, 13.17, 13.25, 13.32, 14.5, 14.57, 14.65]
    shift = lambda a: anim("transform", [f"{v} 0" for v in (a, a*5, -a*3, a*4, a, -a*4, a*4, a)], jit, True, "translate")
    o += f'<g fill="{CYAN}" opacity=".75"><g id="em">{em}</g>{shift(-1)}</g><g fill="{MAG}" opacity=".75"><use href="#em"/>{shift(1)}</g><g fill="{RED}"><use href="#em"/></g>'
    # motion trails follow the exact flight path, longer when faster
    cum = [0]
    for a, b in zip(S, S[1:]): cum.append(cum[-1]+math.dist(a[:2], b[:2]))
    path = "M"+"L".join(f"{f(s[0])} {f(s[1])}" for s in S)
    dash = [f"0 {f(cum[max(0, i-6)])} {f(max(.1, cum[i]-cum[max(0, i-6)]))} 9999" for i in range(T)]
    tr = anim("stroke-dasharray", dash+dash[-1:])
    for c, dy in ((RED, 6), (CYAN, -7)):
        o += f'<path d="{path}" fill="none" stroke="{c}" stroke-width="2.8" stroke-linecap="round" opacity=".65" transform="translate(0 {dy})" stroke-dasharray="0 0 .1 9999">{tr}</path>'
    # webs: fired just before each swing, drifting away after release
    line, vis = [], []
    for i, s in enumerate(cyc):
        t = i*STEP; hx, hy = hand(s); tip, on = (hx, hy), 0
        for ax, a, b in webs:
            if a-.2 <= t+1e-6 and t < b-1e-6: g = min(1, (t-a+.2)/.2); tip, on = (hx+(ax-hx)*g, hy+(AY-hy)*g), 1
        line.append((hx, hy, *tip)); vis.append(on)
    o += '<line stroke="#fff" stroke-width="1.8" stroke-linecap="round">' + "".join(anim(n, [f(l[j]) for l in line]) for j, n in enumerate(("x1", "y1", "x2", "y2"))) + steps(vis[:T]) + "</line>"
    for ax, a, b in webs:
        hx, hy = hand(S[round(b/STEP)-1]); e = min(D-.01, b+.7)
        o += f'<path d="M{ax} {AY}Q{f((ax+hx)/2-14)} {f((AY+hy)/2+22)} {f(hx)} {f(hy)}" fill="none" stroke="#fff" stroke-width="1.4" opacity="0">{pulse([(b-.02, 0), (b, .85), (e, 0)])}</path>'
        o += f'<path d="{web(ax, AY, 11, 0, 5.4, 7, 2)}" fill="none" stroke="#fff" opacity="0">{pulse([(max(0, a-.06), 0), (a+.03, 1), (b, .9), (e, 0)])}</path>'
    # Loop
    o += "<g>" + anim("transform", [f"{f(s[0])} {f(s[1])}" for s in cyc], kind="translate") + "<g>" + anim("transform", [f(s[2]) for s in cyc], kind="rotate")
    for face in (1, -1):
        for p in poses:
            on = [s[3] == p and s[4] == face for s in S]
            if any(on): o += f'<g opacity="{int(on[0])}"><use href="#{p}" transform="scale({SC*face} {SC})"/>{steps(on)}</g>'
    save(name, W, ROWS["verse"][1], framed("verse", W, H, o + "</g></g></g>"), label + ", with Loop swinging across the calendar and revealing a red spider")

# ------------------------------------------------------------------ cards, stats, tags
VIOLET = "#A24BFF"
LANG = {"TypeScript": CYAN, "JavaScript": "#FFC83D", "Python": VIOLET, "HTML": RED}

def cards():
    halo = 'paint-order="stroke" stroke="#12101F" stroke-width="4" stroke-linejoin="round"'
    for i, p in enumerate(DATA["projects"]):
        W, H = 410, 178; c, deep = [(RED, "#5E0A24"), (VIOLET, "#34145F"), (CYAN, "#063F63")][i % 3]; rng = random.Random(40+i)
        title = p["name"].strip("-"); title = title if len(title) < 26 else title.split("-")[0]
        lines = textwrap.wrap(" ".join(p["description"].split()), 47)
        if len(lines) > 3: lines = lines[:3]; lines[2] = lines[2][:44].rsplit(" ", 1)[0].rstrip(",.;:—") + "…"
        o = f'<defs><clipPath id="k"><path d="M3 3H{W-9}V{H-9}H3Z"/></clipPath></defs><path d="M9 9H{W-2}V{H-2}H9Z" fill="{c}"/><g clip-path="url(#k)"><path d="M0 0H{W}V{H}H0Z" fill="#12101F"/>'
        o += f'<path d="M{W-92} 0H{W}V{H}H{W-30}Z" fill="{deep}"/>' + halftone(W-190, 0, W, H, 10, lambda x, y: (x-W+170)/190 - y/300, c, .55)
        if i % 3 == 0: o += f'<path d="{web(W-8, 2, 92, 1.571, 3.142, 5, 4, rng)}" fill="none" stroke="{INK}" stroke-width="2"/>'
        else:
            d, win = skyline(W-120, W, H-6, 18, 78, rng, 18, 34, .3); o += f'<path d="{d}" fill="{INK}"/><path d="{win}" fill="{c}"/>'
        o += f'<path d="M3 3H11V{H}H3Z" fill="{c}"/></g><path d="M3 3H{W-9}V{H-9}H3Z" fill="none" stroke="{c}" stroke-width="2.5"/>'
        o += text(26, 40, title, 22, "#fff", 800) + "".join(text(26, 68+k*21, l, 14.5, "#E4D8E6", 500, "start", halo) for k, l in enumerate(lines))
        bits = [f"{p[k]} {n}{'s' * (p[k] != 1)}" for k, n in (("stars", "star"), ("forks", "fork")) if p[k]] + ["updated " + dt.date.fromisoformat(p["pushed"]).strftime("%b %Y")]
        o += f'<circle cx="32" cy="146" r="6" fill="{LANG.get(p["language"], IVORY)}"/>' + text(45, 151, "  ·  ".join([p["language"]] + bits), 14, IVORY, 500, "start", halo)
        row = f"cards{i//2+1}"; k = 1.16; x = 520*(i % 2)
        o = slice_(row, x, 520) + f'<g transform="translate({28 if i % 2 == 0 else 520-28-W*k:.0f} 3) scale({k})">{o}</g>'
        save(f"projects/{title.lower()}.svg", 520, ROWS[row][1], o, f"{title}: {p['description']}")

def stats():
    W, H = 1040, 190; days = [d for w in DATA["weeks"] for d in w]; best = run = 0
    for d in days: run = run+1 if d[2] else 0; best = max(best, run)
    items = [(DATA["total"], "contributions in a year", RED), (sum(d[2] > 0 for d in days), "active days", MAG), (best, "days, longest streak", "#fff"), (DATA["original_repos"], "original public repos", IVORY)]
    o = f'<rect width="{W}" height="{H}" rx="14" fill="{INK}"/>' + halftone(640, 0, W-6, 110, 12, lambda x, y: (x-680)/420*(1-y/110), PURPLE)
    for i, (n, l, c) in enumerate(items):
        d, _ = letter(str(n), 50, .19, 30+i); x = 34+i*252
        o += f'<g transform="translate({x} 26)">{misprint(d, c, 1.8)}</g>' + text(x, 104, l, 17, IVORY, 600)
    tot = sum(n for _, n in DATA["languages"]); x = lx = 34
    for l, n in DATA["languages"]:
        w = (W-68)*n/tot; c = LANG.get(l, IVORY); s = f"{l} {n} repo{'s' * (n != 1)}"
        o += f'<path d="M{f(x+5)} 124H{f(x+w+1)}L{f(x+w-4)} 138H{f(x)}Z" fill="{c}"/><circle cx="{lx+6}" cy="163" r="6" fill="{c}"/>' + text(lx+19, 168, s, 15.5, IVORY)
        x += w; lx += round(50+len(s)*8.2)
    save("stats.svg", W, ROWS["stats"][1], framed("stats", W, H, o), ", ".join(f"{n} {l}" for n, l, _ in items) + ". Languages: " + ", ".join(f"{l} {n}" for l, n in DATA["languages"]))

def intro():
    W, H = 1040, ROWS["intro"][1]; o = slice_("intro"); made = []
    for i, (s, c) in enumerate((("DEVELOPER", RED), ("AI BUILDER", CYAN), ("DATA SCIENCE", VIOLET), ("OPEN SOURCE", MAG))):
        d, w = letter(s, 19, .17, 50+i); made.append((d, round(w)+46, c))
    x = (W-sum(w+10 for _, w, _ in made)+10)/2
    for d, w, c in made:
        o += (f'<g transform="translate({f(x)} 6)"><path d="M13 6H{w-1}L{w-9} 42H5Z" fill="{c}"/><path d="M9 2H{w-5}L{w-13} 38H1Z" fill="{INK}" stroke="{c}" stroke-width="2"/>'
              f'<path transform="translate(21 11)" d="{d}" fill="{IVORY}"/></g>'); x += w+10
    halo = f'paint-order="stroke" stroke="{INK}" stroke-width="5" stroke-linejoin="round"'
    o += text(W/2, 87, "Computer Science and Data Science student.", 21, "#FFF6EA", 700, "middle", halo)
    o += text(W/2, 120, "I build products with AI, software development and creativity. Open to collaboration and open source.", 17, IVORY, 500, "middle", halo)
    save("intro.svg", W, H, o, "Developer, AI builder, data science, open source. Computer Science and Data Science student building products with AI, software development and creativity. Open to collaboration and open source.")
    # two link tiles that meet in the middle of the page
    H = ROWS["links"][1]; halo += ' text-decoration="underline"'
    save("link-portfolio.svg", 520, H, slice_("links", 0, 520) + f'<path d="M500 39L508 15" stroke="{IVORY}" stroke-width="2"/>' + text(488, 34, "Portfolio", 21, "#6FE3FF", 600, "end", halo), "Portfolio")
    save("link-repositories.svg", 520, H, slice_("links", 520, 520) + text(2, 34, "All repositories", 21, "#6FE3FF", 600, "start", halo), "All repositories")

def heading():
    d, w = letter("FEATURED PROJECTS", 34, .15, 12)
    o = (f'<g transform="translate(270 34)"><path d="M16 0H500L478 74H0Z" fill="{INK}" stroke="{RED}" stroke-width="2.5"/><g transform="translate(56 37)">{emblem(2.7)}</g>'
         f'<g transform="translate(100 17) scale({370/w:.3f})">{misprint(d, IVORY, 1.3)}</g><path d="{brush([(104,60),(250,58),(430,55)], 5, random.Random(8), .3)}" fill="{RED}"/></g>')
    save("heading-projects.svg", 1040, ROWS["heading"][1], slice_("heading") + o, "Featured projects")

if __name__ == "__main__":
    hero(); footer(); cards(); stats(); intro(); heading()
    contribution_verse("contribution-verse.svg"); contribution_verse("contribution-verse-static.svg", False)
    save("loop-sprite.svg", 600, 130, "".join(f'<g transform="translate({65+i*118} 62)">{loop(p, 2.4, True)}</g>' for i, p in enumerate(POSES)), "Loop sprite poses")
    save("spider-emblem.svg", 120, 80, f'<g transform="translate(60 40)">{emblem(4.8)}</g>', "Spider emblem")
