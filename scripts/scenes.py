"""The two illustrated banners: hero and footer."""
import math, random
from art import *
from backdrop import ROWS, slice_

GLITCH = ("@keyframes a{0%,91%,97%,100%{transform:none}92%{transform:translate(-9px,2px)}94%{transform:translate(6px,-2px)}95.5%{transform:translate(-4px,0)}}"
          "@keyframes b{0%,91%,97%,100%{transform:none}92.5%{transform:translate(8px,-1px)}94.5%{transform:translate(-7px,2px)}}"
          ".g1{animation:a 6s steps(1) infinite}.g2{animation:b 6s steps(1) infinite}"
          "@keyframes tw{0%,100%{opacity:1}50%{opacity:.3}}.tw{animation:tw 4s ease-in-out infinite}"
          "@keyframes sw{0%,100%{transform:rotate(-2.2deg)}50%{transform:rotate(2.2deg)}}"
          ".sw{transform-origin:15px -47px;animation:sw 5s ease-in-out infinite}"
          "@media(prefers-reduced-motion:reduce){*{animation:none!important}}")

def dots_edge(w, depth):
    """Ink dots that shrink with depth: lets a panel dissolve into a light or dark page."""
    return halftone(0, 0, w, depth, 11, lambda x, y: 1.25*(1-y/depth)**.8, INK, 1, .785)

def hero():
    W, H, B = 1280, 470, 412; rng = random.Random(11); cx, cy = 968, 196
    far = lambda x, y: math.hypot((x-cx)/1.5, y-cy)
    o = (f'<defs><clipPath id="p"><path d="M0 0H{W}V{B}H0Z"/></clipPath><clipPath id="r"><path d="M716 0H{W}V{B}H590Z"/></clipPath>'
         '<pattern id="sh" width="2.2" height="2.2" patternUnits="userSpaceOnUse" patternTransform="rotate(35)"><circle cx="1.1" cy="1.1" r=".62" fill="#6B2F6E"/></pattern></defs>')
    o += f'<path d="M0 0H{W}V{B}H0Z" fill="{INK}"/><g clip-path="url(#p)">'
    # left: purple night with a magenta slash
    o += f'<path d="M0 0H230L64 {B}H0Z" fill="{PURPLE}"/><path d="M150 0H196L30 {B}H-16Z" fill="{MAG}" opacity=".8"/>'
    o += halftone(0, 0, 330, B, 12, lambda x, y: .95-(x+y*.4)/300, RED, .75)
    o += halftone(300, 150, 720, B, 12, lambda x, y: ((y-190)/330)*(x-260)/420, "#5A2390", .8)
    d, win = skyline(-10, 720, B, 24, 112, rng)
    o += f'<path d="{d}" fill="#1D1233"/><path class="tw" d="{win}" fill="{MAG}" opacity=".8"/>'
    # right: burst panel
    o += f'<g clip-path="url(#r)"><path d="M590 0H{W}V{B}H590Z" fill="{MAG}"/>'
    rays = ""
    for i in range(26):
        a = i*6.283/26 + rng.uniform(-.05, .05); q = a + rng.uniform(.04, .1)
        rays += poly([(cx, cy), (cx+900*math.cos(a), cy+900*math.sin(a)), (cx+900*math.cos(q), cy+900*math.sin(q))])
    o += f'<path d="{rays}" fill="#A3006F"/>'
    blob = [(cx+math.cos(a)*r*1.5, cy+math.sin(a)*r) for a, r in ((i*6.283/22, (205 if i % 2 else 138)*rng.uniform(.88, 1.12)) for i in range(22))]
    o += f'<path d="{poly([(x+12, y+9) for x, y in blob])}" fill="{INK}"/><path d="{poly(blob)}" fill="{CYAN}" stroke="{INK}" stroke-width="5" stroke-linejoin="round"/>'
    o += halftone(680, 10, 1260, 400, 13, lambda x, y: (far(x, y)-60)/150 if far(x, y) < 134 else 0, "#0077C8", .75)
    o += halftone(590, 0, W, 330, 14, lambda x, y: (190-y)/240 + abs(x-cx)/900 - .12 if far(x, y) > 205 else 0, RED, .95)
    d, _ = skyline(580, 1290, B, 46, 150, random.Random(5))
    o += f'<path d="{d}" fill="#5B1C86"/>' + halftone(590, 270, W, B, 10, lambda x, y: (y-265)/190, INK, .55)
    d, win = skyline(560, 1290, B, 20, 92, random.Random(8), 34, 84, .5)
    o += f'<path d="{d}" fill="{INK}"/><path class="tw" d="{win}" fill="{CYAN}"/></g>'
    o += f'<path d="M716 0L590 {B}" stroke="{INK}" stroke-width="16"/><path d="M722 0L596 {B}" stroke="{IVORY}" stroke-width="4"/>'
    # motion lines
    ml = ""
    for _ in range(20):
        a = 2.62 + rng.uniform(-.34, .34); r0 = rng.uniform(120, 190); r1 = r0 + rng.uniform(40, 130); n = rng.uniform(1, 2.6)
        ml += poly([(cx+r0*math.cos(a), cy+r0*math.sin(a)), (cx+r1*math.cos(a)-n, cy+r1*math.sin(a)+n), (cx+r1*math.cos(a)+n, cy+r1*math.sin(a)-n)])
    o += f'<path d="{ml}" fill="#fff" opacity=".9"/><path d="{web(W, 0, 190, 1.62, 3.1, 6, 5)}" fill="none" stroke="{INK}" stroke-width="3"/>'
    # Loop, mid-swing
    pose = dict(s=(0,-8), h=(-10,15), k=(8,-19), near=[(13,-27),(15,-47)], far=[(19,3),(36,2)], nl=[(13,20),(6,37)], fl=[(-22,27),(-41,23)],
                feet=(28,95), tilt=10, open=True, scarf=[(-1,-12),(-20,-21),(-36,-10),(-54,-23),(-70,-16)])
    X, Y, S = cx-14, 214, 3.55
    cord = "M15-47L44-130"
    o += (f'<g transform="translate({X} {Y}) scale({S})"><g class="sw"><path d="{cord}" stroke="{INK}" stroke-width="2.6"/><path d="{cord}" stroke="#fff" stroke-width="1.2"/>'
          f'{loop(pose, 1.5, True, "url(#sh)")}</g></g>')
    # lettering
    o += '<g transform="rotate(-5 60 300)">'
    d1, w1 = letter("SWING THROUGH", 72, .16, 21)
    o += f'<g transform="translate(84 112) scale({520/w1:.3f})">{misprint(d1, "#FFF6EA", 2.5)}</g>'
    d2, w2 = letter("THE CODEBASE", 100, .2, 8)
    o += (f'<g transform="translate(62 206) scale({600/w2:.3f})"><path d="{d2}" fill="{INK}" stroke="{INK}" stroke-width="13" stroke-linejoin="round"/>'
          f'{misprint(d2, RED, 4, True)}</g>')
    o += f'<path d="{brush([(74,338),(300,330),(640,318)], 10, rng, .3)}" fill="{IVORY}"/><path d="{brush([(330,351),(480,344),(590,338)], 6, rng, .3)}" fill="{RED}"/>'
    o += f'<path d="{splat(650,210,60,rng,16)}{splat(60,250,44,rng,12)}" fill="{RED}"/></g>'
    # credit box
    o += (f'<g transform="translate(70 34)"><path d="M6 6H290V42H6Z" fill="{RED}"/><path d="M0 0H284V36H0Z" fill="{IVORY}" stroke="{INK}" stroke-width="2"/>'
          + text(142, 25, "BANDI KUMAR SWAMY", 19, INK, 800, "middle", 'letter-spacing="2.5"') + "</g></g>")
    k = 984/W; y = 62 + B*k
    strip = halftone(28, int(y), 1012, int(y)+42, 8, lambda a, b: .95-(b-y)/46, IVORY, 1, 0)
    o = (f'{slice_("hero")}<path d="M28 {y:.0f}H1012V{y+42:.0f}H28Z" fill="{INK}" opacity=".7"/>{strip}<g transform="translate(28 62) scale({k:.4f})">{o}<path d="M0 0H{W}V{B}H0Z" fill="none" stroke="{IVORY}" stroke-width="1.6" opacity=".7"/></g>')
    save("hero.svg", 1040, ROWS["hero"][1], o, "Swing through the codebase. Comic-book banner of Loop, a hooded courier-coder, swinging past a city skyline.", GLITCH)

def footer():
    W, H = 1280, 400; rng = random.Random(4); T = 46; mx, my, R = 640, 218, 128
    away = lambda x, y: math.hypot(x-mx, y-my)
    o = f'<defs><linearGradient id="s" x2="0" y2="1"><stop offset="0" stop-color="{INK}"/><stop offset=".55" stop-color="{PURPLE}"/><stop offset="1" stop-color="#7A0B5E"/></linearGradient></defs>'
    o += f'<g transform="translate(0 {T+6}) scale(1 -1)">{dots_edge(W, T+6)}</g><path d="M0 {T}H{W}V{H}H0Z" fill="url(#s)"/>'
    o += f'<circle cx="{mx-5}" cy="{my+2}" r="{R}" fill="{CYAN}" opacity=".7"/><circle cx="{mx}" cy="{my}" r="{R}" fill="{RED}"/>'
    o += halftone(mx-R, my-R, mx+R, my+R, 11, lambda x, y: (y-my+70)/190 if away(x, y) < R-5 else 0, MAG, .95)
    o += halftone(0, 190, W, 360, 13, lambda x, y: (y-200)/190*(.35+abs(x-mx)/900) if away(x, y) > R+10 else 0, RED, .7)
    d, _ = skyline(0, W, 360, 40, 150, random.Random(19), 30, 70); o += f'<path d="{d}" fill="#431A6B"/>'
    d, win = skyline(0, W, 372, 20, 100, random.Random(23), 34, 80, .45)
    o += f'<path d="{d}" fill="#180E2B"/><path class="tw" d="{win}" fill="{MAG}"/>'
    # suspension bridge
    br = "M0 318H430V326H0Z" + "".join(f"M{x} 190h10v180h-10ZM{x+26} 190h10v180h-10ZM{x-4} 186h44v10h-44ZM{x} 236h36v7h-36Z" for x in (70, 320))
    hang = "".join(f"M{x} {188+(1-((x-213)/125)**2)*106:.0f}V318" for x in range(100, 330, 14))
    o += f'<path d="{br}" fill="{INK}"/><path d="M-30 200Q0 196 88 188Q213 400 338 188Q400 290 452 322{hang}" fill="none" stroke="{INK}" stroke-width="2.6"/>'
    # rooftop
    o += (f'<path d="M380 350H930V{H}H380Z" fill="{INK}"/><path d="M368 338H942V353H368Z" fill="#1B1230"/><path d="M368 338H942" stroke="{RED}" stroke-width="3"/><path d="M0 372H{W}V{H}H0Z" fill="{INK}"/>'
          f'<path d="M846 338V276M834 290H858M838 300H854M900 338v-26h24v26" stroke="{INK}" stroke-width="5" fill="none"/>')
    # Loop from behind, sitting on the ledge beside a laptop
    body = "M-31 0C-35-28-31-50-17-60L17-60C31-50 35-28 31 0Z"; hood = "M-21-58C-27-82-17-100 1-101C19-100 27-82 21-58C12-50-12-50-21-58Z"
    armL = "M-21-54C-38-46-46-22-47-1L-35-1C-34-18-28-30-20-36Z"; armR = "M21-54C38-46 46-22 47-1L35-1C34-18 28-30 20-36Z"
    scarf = poly(spline([(8,-58),(34,-70),(58,-60),(88,-74),(112,-66)]) + spline([(110,-58),(88,-62),(58,-48),(34,-56),(6,-48)]))
    sil = scarf+body+hood+armL+armR
    o += (f'<g transform="translate(640 339) scale(1.22)"><path d="{sil}" fill="{CYAN}" transform="translate(-4 1)"/><path d="{sil}" fill="{INK}" stroke="{INK}" stroke-width="5" stroke-linejoin="round"/>'
          f'<path d="{armL}{armR}" fill="#8C6486"/><path d="{body}" fill="{IVORY}"/><path d="M4-60L17-60C31-50 35-28 31 0H12C20-22 16-44 4-60Z" fill="{HOOD_S}"/><path d="M-32-6H32V0H-32Z" fill="{RED}"/>'
          f'<path d="{scarf}" fill="{MAG}"/><path d="{hood}" fill="{IVORY}" stroke="{INK}" stroke-width="2.5"/><path d="M6-100C19-98 27-82 21-58C16-54 10-52 4-52C14-68 14-86 6-100Z" fill="{HOOD_S}"/>'
          f'<path d="M-25-76C-24-112 24-112 25-76" fill="none" stroke="{INK}" stroke-width="4.5"/><path d="M-30-84h8v18h-8ZM22-84h8v18h-8Z" fill="{RED}" stroke="{INK}" stroke-width="2"/>'
          f'<path d="M-22-57C-12-48 12-48 22-57L20-47C10-40-10-40-20-47Z" fill="{MAG}" stroke="{INK}" stroke-width="1.5"/><path d="M-7-32L-15-24L-7-16M7-32L15-24L7-16" fill="none" stroke="{RED}" stroke-width="4"/>'
          f'<path d="M-92-26L-60-26L-56-1H-96Z" fill="#2B3350" stroke="{INK}" stroke-width="2.5"/><path class="tw" d="M-89-23L-63-23L-60-4H-92Z" fill="{CYAN}"/><path d="M-100-3H-52V1H-100Z" fill="{IVORY}"/></g>')
    d, _ = letter("JUST A KID", 36, .13, 5); d2, _ = letter("WHO CODES...", 36, .13, 9)
    o += (f'<g transform="translate(934 112) rotate(-5)"><path d="{d}" fill="{IVORY}"/><path transform="translate(34 54)" d="{d2}" fill="{IVORY}"/>'
          f'<path d="{brush([(70,108),(170,104),(270,98)], 6, rng, .3)}" fill="{RED}"/></g>')
    o = f'{slice_("footer")}<g transform="scale({1040/W})">{o}</g>'
    save("footer.svg", 1040, ROWS["footer"][1], o, "Just a kid who codes... Loop sits on a rooftop ledge with a laptop, looking out over the city at night.", GLITCH)
