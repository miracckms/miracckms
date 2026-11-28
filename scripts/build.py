"""Builds the static profile cards into assets/. Standard library only.

Usage: python3 scripts/build.py [card ...]     (no arguments builds everything)
"""
import os
import random
import sys

import sprites as S
from pixel import (EASE_IN_OUT, EASE_OUT, HIDDEN, P, U, Card, at, box, cells, col, disc, keyframes, measure, n,
                   sprite)

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ASSETS = os.path.join(ROOT, "assets")
W = 840

NAME = "Miraç Çekmiş"
ROLE = "Software Team Lead · Full Stack Developer"
FAINT = ' opacity=".14"'


def hero_sprite(name, flip=False, colors=None, u=U):
    return sprite(S.HERO[name], colors or S.HERO_COLORS, u=u, outline="ink", flip=flip)


# --------------------------------------------------------------------------------------
# Hero: dusk over the Bosphorus
# --------------------------------------------------------------------------------------

def bridge_cells(x0, x1, deck, tower_h=11):
    """Suspension bridge silhouette between art-pixel columns x0 and x1."""
    span = x1 - x0
    t1, t2 = x0 + span // 4, x1 - span // 4
    out = box(x0, deck, span, 1)
    for t in (t1, t2):
        out |= box(t, deck - tower_h, 2, tower_h + 6)
        out |= box(t - 1, deck - tower_h + 2, 4, 1)
    mid = (t1 + t2 + 1) / 2
    half = (t2 - t1) / 2
    for x in range(t1 + 2, t2):  # main cable sags to just above the deck
        y = deck - 2 - round((tower_h - 3) * ((x + .5 - mid) / half) ** 2)
        out.add((x, y))
        if (x - t1) % 3 == 0:
            out |= box(x, y, 1, deck - y)
    for x in range(x0, t1):  # back stays
        y = deck - 1 - round((tower_h - 2) * (x - x0) / (t1 - x0))
        out.add((x, y))
    for x in range(t2 + 2, x1):
        y = deck - 1 - round((tower_h - 2) * (x1 - 1 - x) / (x1 - t2 - 2))
        out.add((x, y))
    return out


def mosque_cells(x, base, r=4, minaret=11):
    """Dome with two minarets; x is the left edge, base the ground row."""
    w = 2 * r + 6
    out = box(x + 2, base - 3, w - 4, 3)
    out |= {c for c in disc(x + w / 2, base - 3, r) if c[1] < base - 3}
    out |= box(x + w // 2 - 0, base - 3 - r - 2, 1, 2)
    for mx in (x, x + w - 1):
        out |= box(mx, base - minaret, 1, minaret)
        out.add((mx, base - minaret - 1))
    return out


def tower_cells(x, base, h=9):
    """Round stone tower with a cone roof."""
    out = box(x, base - h, 4, h)
    out |= box(x - 1, base - h, 6, 1)
    out |= box(x, base - h - 1, 4, 1) | box(x + 1, base - h - 3, 2, 2) | {(x + 1, base - h - 4)}
    return out


def shore_cells(x0, x1, base, seed, tall=6):
    """Low skyline of blocks."""
    rnd = random.Random(seed)
    out, x = set(), x0
    while x < x1:
        w = rnd.choice((2, 3, 3, 4))
        h = rnd.randint(2, tall)
        out |= box(x, base - h, min(w, x1 - x), h)
        x += w
    return out


def dusk_scene(c, w, h, horizon, sun_x, roof_x):
    """Sky, sun, far shore, water and the rooftop. Everything is in SVG units, horizon on the pixel grid."""
    gw, gh, hz = w // U, h // U, horizon // U
    rnd = random.Random(7)

    # sky bands, bottom of each band as a fraction of the horizon
    bands = [("navy", .34), ("plum", .62), ("red", .8), ("orange", .93), ("yellow", 1)]
    y = 0
    for i, (colr, frac) in enumerate(bands):
        y1 = round(hz * frac) * U
        c.add(f'<rect y="{y}" width="{w}" height="{y1 - y}" fill="{col(colr)}"/>')
        if i:
            c.add(f'<rect y="{y}" width="{w}" height="{2 * U}" fill="{c.dither(bands[i - 1][0])}"/>')
        y = y1

    # stars in the top band
    c.css(keyframes("tw", [(0, "opacity:1"), (50, "opacity:.15"), (100, "opacity:1")]))
    for i in range(26):
        sx, sy = rnd.randrange(2, gw - 2), rnd.randrange(2, round(hz * .3))
        colr = rnd.choice(("white", "white", "cyan", "yellow"))
        c.add(f'<rect x="{sx * U}" y="{sy * U}" width="{U}" height="{U}" fill="{col(colr)}" '
              f'style="animation:tw {n(rnd.uniform(2.2, 5))}s steps(3,end) {n(-rnd.uniform(0, 5))}s infinite"/>')

    # sun
    sx = sun_x // U
    sy = hz - 5
    c.add(cells(disc(sx, sy, 16), "#ffcd7538"), cells(disc(sx, sy, 13), "yellow"), cells(disc(sx - 1, sy - 1, 9), "#fff3c4"))

    # drifting clouds, tinted by the dusk
    cloud_cols = {"W": "#f08f9a", "S": "red"}
    cloud_big, cbw, _ = sprite(S.CLOUD, cloud_cols)
    cloud_small, csw, _ = sprite(S.CLOUD_SMALL, cloud_cols)
    c.css(keyframes("drift", [(0, f"transform:translateX({w + 40}px)"), (100, "transform:translateX(-140px)")]))
    for i, (spr, cy, dur) in enumerate(((cloud_big, .44, 70), (cloud_small, .55, 52), (cloud_big, .7, 90), (cloud_small, .38, 61))):
        delay = -dur * (i * .27 + .12)
        c.add(f'<g style="animation:drift {dur}s linear {n(delay)}s infinite" transform="translate({n(w * (.15 + .25 * i))} 0)">'
              f'{at(spr, 0, round(hz * cy) * U)}</g>')

    # birds
    bird = ['K.K', '.K.']
    b1, _, _ = sprite(bird, {"K": "ink"})
    b2, _, _ = sprite(['...', 'KKK'], {"K": "ink"})
    c.css(keyframes("fly", [(0, "transform:translate(-60px,0)"), (100, f"transform:translate({w + 60}px,-50px)")]))
    for i, (bx, by) in enumerate(((0, 0), (22, 10), (-18, 16))):
        c.add(f'<g style="animation:fly 34s linear {-11 - i * .0}s infinite" transform="translate(-60 0)">'
              f'{at(c.frames([b1, b2], .5, i * .13), bx, round(hz * .5) * U + by)}</g>')

    # far shore
    base = hz
    bx0, bx1 = (gw // 4, gw - 14) if gw < 150 else (56, 150)
    far = shore_cells(0, bx0 + 6, base, 3, 5) | box(0, base - 3, bx0 + 6, 3) | mosque_cells(6, base - 3, 4, 12)
    far |= bridge_cells(bx0, bx1, base - 3)
    far |= shore_cells(bx1 - 6, gw, base, 5, 7) | box(bx1 - 6, base - 2, gw - bx1 + 6, 2) | mosque_cells(bx1 + 2, base - 4, 3, 10)
    if gw >= 150:
        far |= tower_cells(38, base - 4, 10)
    c.add(cells(far, "plum"))
    # lit windows
    lit = [(x, y) for (x, y) in sorted(far) if (x * 7 + y * 13) % 23 == 0 and y > base - 6 and (x < bx0 + 4 or x > bx1 - 4)]
    for i, (x, y) in enumerate(lit):
        c.add(f'<rect x="{x * U}" y="{y * U}" width="{U}" height="{U}" fill="{P["yellow"]}" '
              f'style="animation:tw {n(3 + (i * 1.7) % 4)}s steps(2,end) {n(-(i * .9) % 5)}s infinite"/>')

    # water
    c.add(f'<rect y="{horizon}" width="{w}" height="{h - horizon}" fill="{P["navy"]}"/>')
    c.add(f'<rect y="{horizon}" width="{w}" height="{2 * U}" fill="{c.dither("plum")}"/>')
    c.add(f'<rect y="{horizon + (gh - hz) // 2 * U}" width="{w}" height="{h}" fill="{c.dither("ink")}" opacity=".55"/>')

    def glints(seed):
        r, out = random.Random(seed), set()
        for row in range(hz + 1, gh - 1):
            spread = 5 + (row - hz) * .55
            for _ in range(2):
                gx = round(sx + r.uniform(-spread, spread))
                out |= box(gx, row, r.randint(1, 4), 1)
        return out

    c.add(c.frames([cells(glints(1), "yellow") + cells(glints(11), "orange"),
                    cells(glints(2), "yellow") + cells(glints(12), "orange")], 1.4))
    ripples = set()
    for _ in range(26):
        ripples |= box(rnd.randrange(0, gw), rnd.randrange(hz + 2, gh - 1), rnd.randint(2, 5), 1)
    c.css(keyframes("ripple", [(0, "transform:translateX(0)"), (50, f"transform:translateX({2 * U}px)"), (100, "transform:translateX(0)")]))
    c.add(f'<g style="animation:ripple 3.2s steps(2,end) infinite">{cells(ripples, "blue")}</g>')

    # ferry crossing
    ferry = [
        "......K.......",
        ".....KK.......",
        "..WWWWWWWWW...",
        "..WKWKWKWKW...",
        "RRRRRRRRRRRRRR",
        ".WWWWWWWWWWWW.",
    ]
    fs, fw, fh = sprite(ferry, {"W": "white", "K": "ink", "R": "red"})
    c.css(keyframes("ferry", [(0, f"transform:translateX({w + 20}px)"), (100, f"transform:translateX(-{fw + 20}px)")]),
          keyframes("bob", [(0, "transform:translateY(0)"), (50, f"transform:translateY({U}px)"), (100, "transform:translateY(0)")]))
    c.add(f'<g style="animation:ferry 46s linear -9s infinite" transform="translate({n(w * .3)} 0)">'
          f'<g style="animation:bob 1.6s steps(2,end) infinite">{at(fs, 0, horizon + 5 * U)}</g></g>')

    # rooftop in the foreground
    rx = roof_x // U
    top = gh - 19
    roof = box(rx, top, gw - rx, gh - top)
    c.add(cells(roof, "ink"), cells(box(rx, top, gw - rx, 1), "slate"))
    c.add(cells(box(gw - 12, top - 5, 7, 5), "ink"), cells(box(gw - 11, top - 4, 2, 2) | box(gw - 8, top - 4, 2, 2), "slate"))
    c.add(cells(box(gw - 18, top - 13, 1, 13) | box(gw - 20, top - 11, 5, 1) | box(gw - 19, top - 8, 3, 1), "ink"))
    c.css(keyframes("beacon", [(0, "opacity:1"), (50, "opacity:0"), (100, "opacity:1")]))
    c.add(f'<rect x="{(gw - 18) * U}" y="{(top - 14) * U}" width="{U}" height="{U}" fill="{P["red"]}" style="animation:beacon 1.8s step-end infinite"/>')
    # brick lines
    bricks = set()
    for row in range(top + 3, gh, 3):
        for bx in range(rx + (row % 2) * 3 + 1, gw, 6):
            bricks |= box(bx, row, 3, 1)
    c.add(cells(bricks, "slate", extra=' opacity=".5"'))
    return rx, top


def hero(compact=False):
    w, h = (480, 560) if compact else (W, 400)
    horizon = 392 if compact else 300
    c = Card(w, h, f"{NAME}. {ROLE}. Istanbul, Türkiye.", bg="navy")
    rx, top = dusk_scene(c, w, h, horizon, sun_x=w // 2 + 20 if compact else 412, roof_x=w - 150 if compact else 660)

    # the developer, sitting on the roof edge with a laptop
    sit = [sprite(S.HERO[k], {**S.HERO_COLORS, "G": "silver", "C": "cyan"}, outline="ink", flip=True)[0] for k in ("sit1", "sit2")]
    hx = rx * U - 3 * U
    hy = (top - 13) * U - U
    c.add(at(c.frames(sit, .32), hx, hy))
    glow = cells(box(0, 0, 1, 3), "cyan")
    c.css(keyframes("glow", [(0, "opacity:.9"), (50, "opacity:.35"), (100, "opacity:.9")]))
    steam = [sprite(S.STEAM[k], {"S": "silver"})[0] for k in ("a", "b")]
    mug, mw, mh = sprite(["WWWW.", "WWWWW", "WWWW.", ".WW.."], {"W": "white"}, outline="ink")
    mx = (rx + 14) * U
    c.add(at(mug, mx, top * U - mh + U), at(c.frames(steam, .9), mx + U, top * U - mh - 3 * U, extra=' opacity=".8"'))

    # words
    tx = 36 if compact else 52
    y0 = 78 if compact else 62
    cap = 40 if compact else 56
    c.css(keyframes("drop", [(0, "transform:translateY(-14px)"), (100, "transform:translateY(0)")]),
          keyframes("hop", [(0, "transform:translateY(0)"), (90, "transform:translateY(0)"), (95, f"transform:translateY(-{2 * U}px)"), (100, "transform:translateY(0)")]),
          keyframes("rise", [(0, "transform:translateY(10px)"), (100, "transform:translateY(0)")]),
          f".rise{{animation:rise .6s {EASE_OUT} both}}")
    c.add(f'<g class="rise" style="animation-delay:.1s">{c.text("Hi, I’m", tx, y0, 20, fill="yellow")}</g>')
    ny = y0 + 18 + cap
    for i, (lx, adv, ch) in enumerate(c.letters(NAME, tx, ny, cap, "big")):
        glyph = c.text(ch, lx, ny, cap, "big", shadow=(cap / 7 * .75, cap / 7 * .75, "ink"))
        c.add(f'<g style="animation:drop .55s {EASE_OUT} {n(.25 + i * .05)}s both">'
              f'<g style="animation:hop 7s steps(4,end) {n(2.2 + i * .09)}s infinite">{glyph}</g></g>')
    if compact:
        ry = ny + 44
        c.add(f'<g class="rise" style="animation-delay:.95s">{c.text("Software Team Lead", tx, ry, 20, shadow=(3, 3, "ink"))}'
              f'{c.text("Full Stack Developer", tx, ry + 34, 20, shadow=(3, 3, "ink"))}</g>')
        ly = ry + 74
    else:
        ry = ny + 42
        c.add(f'<g class="rise" style="animation-delay:.95s">{c.text(ROLE, tx, ry, 20, shadow=(3, 3, "ink"))}</g>')
        ly = ry + 34
    pin, pw, _ = sprite([".RRR.", "RRWRR", "RRRRR", ".RRR.", "..R.."], {"R": "orange", "W": "ink"}, u=3)
    c.add(f'<g class="rise" style="animation-delay:1.15s">{at(pin, tx, ly - 15)}{c.text("Istanbul, Türkiye", tx + pw + 10, ly, 15, fill="yellow", shadow=(2, 2, "ink"))}</g>')

    # prompt
    arrow, aw, _ = sprite(["WWWWW", ".WWW.", "..W.."], {"W": "white"})
    c.css(keyframes("blink", [(0, "opacity:1"), (60, "opacity:0"), (100, "opacity:1")]),
          keyframes("nudge", [(0, "transform:translateY(0)"), (50, f"transform:translateY({U}px)"), (100, "transform:translateY(0)")]))
    py = h - 30
    c.add(f'<g style="animation:blink 1.3s step-end infinite">{c.text("Scroll to start", tx + aw + 12, py, 15, shadow=(2, 2, "ink"))}</g>'
          f'<g style="animation:nudge .65s steps(2,end) infinite">{at(arrow, tx, py - 13)}</g>')
    return c


# --------------------------------------------------------------------------------------
# Career quest: a level that plays itself
# --------------------------------------------------------------------------------------

STAGES = [
    # company, role, dates, pickups, obstacles as (distance, kind) with kind in token / bug / pit
    ("Piri Medya", "Developer", "Mar 2020 - Jul 2020", ["HTML", "CSS", "JavaScript", "Java"],
     [(30, "token"), (62, "bug"), (95, "token"), (124, "bug")]),
    ("BCM Makina & Kimya", "Full-Stack Developer", "Jan 2021 - Aug 2021", ["C#", ".NET", "Angular"],
     [(40, "pit"), (80, "bug"), (116, "token")]),
    ("Teamso", "Software Developer", "Aug 2021 - Jan 2024", ["Spring Boot", "Vue.js", "Redis"],
     [(36, "bug"), (76, "pit"), (116, "bug")]),
    ("Teamso", "Software Team Lead", "2024 - Present", ["AWS", "Kubernetes", "Scrum"],
     [(28, "bug"), (62, "pit"), (100, "token")]),
]
MATES = [("cyan", "sky"), ("lime", "green"), ("orange", "red"), ("white", "silver"), ("sky", "blue"), ("#f08f9a", "red")]
QUAD_OUT, QUAD_IN = "cubic-bezier(.33,.67,.67,1)", "cubic-bezier(.33,0,.67,.33)"


def quest():
    from pixel import Timeline
    H, PLAY = 440, 312
    c = Card(W, H, "Career quest: Developer at Piri Medya (2020), Full-Stack Developer at BCM Makina & Kimya (2021), "
                   "Software Developer at Teamso (2021 to 2024), Software Team Lead at Teamso (2024 to present).", bg="cyan")
    L, V, HX, GY = 150, 36.0, 58, 62           # stage length, speed, hero column, ground row (art pixels)
    RUN, PAUSE, FINALE, WIPE, JUMP = L / V, 1.7, 4.6, .5, .62
    T = 3 * (RUN + PAUSE) + RUN + FINALE + WIPE
    tl = Timeline(T)
    ts = [k * (RUN + PAUSE) for k in range(4)]
    arrive = [t + RUN for t in ts]
    t_end = arrive[3] + FINALE
    world_w = 4 * L + W // U
    loop = f"{n(T)}s linear {n(-(t_end - 1.2))}s infinite"   # opens on the finale: a frozen first frame is the full poster
    rnd = random.Random(21)

    # ---- sky: one colour per stage, each fading in over the previous
    skies = ["cyan", "sky", "blue", "navy"]
    for k in range(1, 4):
        c.css(tl.track(f"sky{k}", "opacity", [(0, 0, "step-end"), (ts[k] - .1, 0), (ts[k] + 1.1, 1), (T, 1)]),
              f".sky{k}{{animation:sky{k} {loop}}}")
        extra = ""
        if k == 3:
            stars = "".join(f'<rect x="{rnd.randrange(2, 208) * U}" y="{rnd.randrange(2, 34) * U}" width="{U}" height="{U}" fill="{P[rnd.choice(("white", "cyan", "yellow"))]}"/>' for _ in range(34))
            moon = cells(disc(170, 14, 7), "white") + cells(disc(173, 12, 6), "navy")
            extra = stars + moon
        c.add(f'<g class="sky{k}"><rect width="{W}" height="{PLAY}" fill="{P[skies[k]]}"/>{extra}</g>')

    # ---- clouds drift on their own
    cloud_big, _, _ = sprite(S.CLOUD, S.CLOUD_COLORS)
    cloud_small, _, _ = sprite(S.CLOUD_SMALL, S.CLOUD_COLORS)
    c.css(keyframes("drift", [(0, f"transform:translateX({W + 40}px)"), (100, "transform:translateX(-140px)")]))
    for i, (spr, cy, dur) in enumerate(((cloud_big, 5, 44), (cloud_small, 14, 31), (cloud_big, 20, 56), (cloud_small, 8, 38))):
        c.add(f'<g style="animation:drift {dur}s linear {n(-dur * (i * .23 + .1))}s infinite" transform="translate({W * (.2 + .2 * i)} 0)" opacity=".9">{at(spr, 0, cy * U)}</g>')

    # ---- hills, half speed
    hills = set()
    hw = 4 * L // 2 + W // U + 4
    import math
    for x in range(hw):
        hgt = round(9 + 5 * math.sin(x / 9) + 3 * math.sin(x / 4.1 + 1))
        hills |= box(x, GY - hgt, 1, hgt)
    c.css(tl.track("hills", "transform", [(0, "translateX(0)")] + [pt for k in range(4) for pt in
          ((ts[k], f"translateX({-k * L * U // 2}px)"), (arrive[k], f"translateX({-(k + 1) * L * U // 2}px)"))] + [(T, f"translateX({-4 * L * U // 2}px)")]),
          f".hills{{animation:hills {loop};transform:translateX({-4 * L * U // 2}px)}}")
    c.add(f'<g class="hills">{cells(hills, "ink", extra=FAINT)}</g>')

    # ---- the world
    world = []
    pits, bugs, tokens = [], [], []          # world columns
    jumps = []                               # (start time)
    pickups = []                             # (time, label)
    for k, (_, _, _, labels, obstacles) in enumerate(STAGES):
        labels = list(labels)
        for d, kind in obstacles:
            t_at = ts[k] + d / V
            cx = k * L + d + HX + 7           # world column the hero's middle crosses at t_at
            if kind == "token":
                tokens.append((cx, GY - 12, t_at))
            else:
                jumps.append(t_at - JUMP / 2)
                tokens.append((cx, GY - 27, t_at))
                (pits if kind == "pit" else bugs).append(cx)
            pickups.append((t_at, labels.pop(0)))

    # ground
    grass, turf, dirt, speck = set(), set(), set(), set()
    for x in range(-4, world_w + 4):
        if any(abs(x - px + .5) < 5 for px in pits):
            continue
        grass.add((x, GY)); turf |= box(x, GY + 1, 1, 2); dirt |= box(x, GY + 3, 1, 14)
        for y in range(GY + 4, GY + 16):
            if rnd.random() < .045:
                speck.add((x, y))
    world.append(cells(dirt, "plum") + cells(speck, "red") + cells(turf, "green") + cells(grass, "lime"))
    wave = sprite(["C..C..C..C", ".CC.CC.CC."], {"C": "cyan"})[0]
    for px in pits:
        world.append(cells(box(px - 5, GY + 2, 10, 16), "blue") + at(c.frames([wave, f'<g transform="translate({U} 0)">{wave}</g>'], .8), (px - 5) * U, (GY + 2) * U))

    # set pieces behind the action
    def tree(x, tall=7):
        return cells(box(x, GY - tall, 2, tall), "plum") + cells(disc(x + 1, GY - tall - 3, 4.2), "green") + cells(disc(x, GY - tall - 4, 2.2), "lime")

    def mast(x):                              # broadcast tower for the media years
        out = set()
        for i in range(30):
            wd = 1 + (30 - i) // 8
            out |= {(x - wd, GY - 1 - i), (x + wd, GY - 1 - i)}
            if i % 4 == 0:
                out |= box(x - wd, GY - 1 - i, 2 * wd + 1, 1)
        dish = cells(disc(x - 9, GY - 5, 3.3) - box(x - 14, GY - 5, 12, 5), "silver") + cells(box(x - 9, GY - 5, 1, 5), "gray")
        return cells(out, "slate") + cells(box(x, GY - 34, 1, 4), "slate") + dish + \
            f'<rect x="{x * U}" y="{(GY - 35) * U}" width="{U}" height="{U}" fill="{P["red"]}" style="animation:beacon 1.2s step-end infinite"/>'

    def factory(x):                           # saw-tooth roof and two stacks
        body = box(x, GY - 12, 30, 12)
        for i in range(3):
            for j in range(5):
                body |= box(x + i * 10 + j, GY - 13 - j, 10 - j - (0 if j else 0), 1) if False else {(x + i * 10 + jj, GY - 13 - j) for jj in range(j, 10)}
        stacks = box(x + 32, GY - 26, 4, 26) | box(x + 38, GY - 20, 4, 20)
        windows = set()
        for i in range(4):
            windows |= box(x + 3 + i * 7, GY - 8, 4, 3)
        puff = sprite([".WW.", "WWWW", ".WW."], {"W": "white"})[0]
        smoke = "".join(f'<g style="animation:smoke 2.4s steps(6,end) {n(-i * .8)}s infinite">{at(puff, (x + 32 + (i % 2) * 6) * U, (GY - 30 + (i % 2) * 6) * U)}</g>' for i in range(3))
        return cells(body, "gray") + cells(stacks, "slate") + cells(box(x + 32, GY - 26, 4, 2) | box(x + 38, GY - 20, 4, 2), "red") + cells(windows, "yellow") + smoke

    def office(x, wd=16, tall=36, tint="navy"):
        wins, dark = set(), set()
        for yy in range(GY - tall + 3, GY - 3, 4):
            for xx in range(x + 2, x + wd - 2, 3):
                (wins if rnd.random() < .6 else dark).add((xx, yy))
                (wins if rnd.random() < .6 else dark).add((xx, yy + 1))
        return cells(box(x, GY - tall, wd, tall), tint) + cells(box(x, GY - tall, wd, 1), "slate") + cells(wins, "cyan") + cells(dark, "slate")

    c.css(keyframes("beacon", [(0, "opacity:1"), (50, "opacity:0"), (100, "opacity:1")]),
          keyframes("smoke", [(0, "opacity:.9;transform:translate(0,0)"), (100, f"opacity:0;transform:translate({3 * U}px,-{9 * U}px)")]))
    world.append(tree(18) + tree(44, 5) + mast(0 * L + HX + 110 - 30) + tree(L + 20, 6))
    world.append(factory(L + HX + 40) + tree(2 * L + 6, 5))
    world.append(office(2 * L + HX + 34, 14, 30) + office(2 * L + HX + 52, 18, 40, "slate") + tree(2 * L + HX + 100, 6))
    world.append(office(3 * L + HX + 30, 16, 34, "ink") + office(3 * L + HX + 110, 20, 46, "ink") + office(3 * L + HX + 134, 14, 30, "slate"))
    for x in range(0, world_w, 9):            # tufts
        if rnd.random() < .5 and not any(abs(x - px) < 8 for px in pits):
            world.append(cells({(x, GY - 1), (x + 2, GY - 1), (x + 1, GY - 2)} if rnd.random() < .5 else {(x, GY - 1)}, "green"))

    # flags
    for k in range(4):
        fx = (k + 1) * L + HX + 18
        cloth = cells(box(1, 0, 8, 5), ("red", "orange", "sky", "lime")[k]) + cells(box(1, 5, 8, 1), "ink") + cells(box(3, 2, 2, 1) | box(6, 2, 1, 1), "white")
        c.css(tl.track(f"flag{k}", "transform", [(0, f"translateY({16 * U}px)", "step-end"), (arrive[k], f"translateY({16 * U}px)", "steps(8,end)"), (arrive[k] + .6, "translateY(0)"), (T, "translateY(0)")]),
              f".flag{k}{{animation:flag{k} {loop}}}")
        world.append(at(cells(box(0, 0, 1, 24), "white") + cells(box(-1, 24, 3, 1) | box(-1, -1, 3, 1), "silver") + f'<g class="flag{k}">{cloth}</g>', fx * U, (GY - 24) * U))

    # bugs
    bug = [sprite(S.BUG[f], S.BUG_COLORS, outline="ink")[0] for f in ("a", "b")]
    for i, bx in enumerate(bugs):
        world.append(at(c.frames(bug, .36, (i % 2) * .18), (bx - 6) * U, (GY - 8) * U))

    # tokens: gone once collected
    coin = [sprite(S.TOKEN[f], S.TOKEN_COLORS, outline="ink")[0] for f in ("a", "b")]
    for i, (tx, ty, t_at) in enumerate(tokens):
        c.css(tl.switch(f"tok{i}", [(0, t_at)]), f".tok{i}{{animation:tok{i} {loop}}}")
        world.append(f'<g class="tok{i}" opacity="0">{at(c.frames(coin, .5), (tx - 5) * U, (ty - 5) * U)}</g>')

    scroll = [(0, "translateX(0)")]
    for k in range(4):
        scroll += [(ts[k], f"translateX({-k * L * U}px)"), (arrive[k], f"translateX({-(k + 1) * L * U}px)")]
    scroll.append((T, f"translateX({-4 * L * U}px)"))
    c.css(tl.track("scroll", "transform", scroll), f".world{{animation:scroll {loop};transform:translateX({-4 * L * U}px)}}")
    c.add(f'<g class="world">{"".join(world)}</g>')

    # ---- the team arrives for the finale
    tf = arrive[3]
    c.css(tl.track("mates", "transform", [(0, f"translateX({-64 * U}px)", "step-end"), (tf + .3, f"translateX({-64 * U}px)"), (tf + 1.6, "translateX(0)"), (T, "translateX(0)")]),
          f".mates{{animation:mates {loop}}}")
    mates = []
    for i, (a, b) in reversed(list(enumerate(MATES))):
        cm = {**S.HERO_COLORS, "Y": a, "O": b}
        fr = [sprite(S.HERO[f], cm, outline="ink")[0] for f in ("idle", "jump")]
        hop = f'<g transform="translate(0 {-3 * U})">{fr[1]}</g>'
        mates.append(at(c.frames([fr[0], hop], .5, round(-i * .083, 3)), (HX - 12 - i * 8) * U, (GY - 17) * U))
    c.add(f'<g class="mates">{"".join(mates)}</g>')

    # ---- the hero
    cheers = [tf + 2.0 + i * .75 for i in range(3)]
    air = [(t, t + JUMP) for t in jumps] + [(t, t + JUMP) for t in cheers]
    running, idle = [], []
    for k in range(4):
        edges = [ts[k]] + [e for a, b in air if ts[k] <= a < arrive[k] for e in (a, b)] + [arrive[k]]
        running += [(edges[i], edges[i + 1]) for i in range(0, len(edges), 2)]
        if k < 3:
            idle.append((arrive[k], ts[k + 1]))
    edges = [tf] + [e for a, b in air if a >= tf for e in (a, b)] + [T]
    waving = [(edges[i], edges[i + 1]) for i in range(0, len(edges), 2)]
    c.css(tl.switch("h-run", running), tl.switch("h-air", air), tl.switch("h-idle", idle), tl.switch("h-wave", waving),
          *(f".h-{k}{{animation:h-{k} {loop}}}" for k in ("run", "air", "idle", "wave")))
    arc = [(0, "translateY(0)")]
    for a, b in sorted(air):
        arc += [(a, "translateY(0)", QUAD_OUT), ((a + b) / 2, f"translateY({-14 * U}px)", QUAD_IN), (b, "translateY(0)")]
    arc.append((T, "translateY(0)"))
    c.css(tl.track("arc", "transform", arc), f".arc{{animation:arc {loop}}}")
    f = {k: hero_sprite(k)[0] for k in ("idle", "blink", "run1", "run2", "jump", "wave", "wave2")}
    c.add(at(
        f'<g class="h-run" opacity="0">{c.frames([f["run1"], f["run2"]], .26)}</g>'
        f'<g class="h-air" opacity="0">{f["jump"]}</g>'
        f'<g class="h-idle" opacity="0">{c.frames([f["idle"], f["idle"], f["idle"], f["blink"]], 1.6)}</g>'
        f'<g class="h-wave">{c.frames([f["wave"], f["wave2"]], .4)}</g>',
        (HX - 1) * U, (GY - 17) * U, cls="arc"))

    # ---- what was picked up, floating off the hero
    def popup(i, t_at, label, fill):
        c.css(keyframes(f"pop{i}", [(0, "opacity:0;transform:translateY(0)", "step-end"),
                                    (tl.p(t_at), "opacity:1;transform:translateY(0)", EASE_OUT),
                                    (tl.p(t_at + 1.0), f"opacity:1;transform:translateY(-{11 * U}px)", "step-end"),
                                    (tl.p(t_at + 1.05), "opacity:0;transform:translateY(0)", "step-end"), (100, "opacity:0;transform:translateY(0)")]),
              f".pop{i}{{animation:pop{i} {loop}}}")
        tw = measure(label, 20) + 6 * U
        px, pyy = (HX + 7) * U - tw / 2, (GY - 29) * U
        plate = (f'<path shape-rendering="crispEdges" fill="{P["ink"]}" d="M{n(px + U)} {pyy}h{n(tw - 2 * U)}v{U}h{U}v{7 * U}h-{U}v{U}h-{n(tw - 2 * U)}v-{U}h-{U}v-{7 * U}h{U}z"/>')
        c.add(f'<g class="pop{i}" opacity="0">{plate}{c.text(label, (HX + 7) * U, pyy + 28, 20, fill=fill, anchor="middle")}</g>')

    for i, (t_at, label) in enumerate(pickups):
        popup(i, t_at, "+" + label, "white")
    for k in range(3):
        popup(20 + k, arrive[k] + .15, "Level up!", "yellow")

    # ---- fireworks for the finale
    spark, sw, _ = sprite(S.SPARK, {"W": "white", "Y": "yellow"})
    c.css(tl.switch("party", [(tf + .6, T)]), f".party{{animation:party {loop}}}",
          keyframes("tw", [(0, "opacity:1"), (50, "opacity:0"), (100, "opacity:1")]))
    sparks = "".join(f'<g style="animation:tw {n(.7 + (i % 3) * .25)}s step-end {n(-i * .19)}s infinite">{at(spark, x, y)}</g>'
                     for i, (x, y) in enumerate(((330, 60), (420, 120), (520, 44), (610, 110), (700, 60), (770, 150), (260, 130))))
    c.add(f'<g class="party">{sparks}</g>')

    # ---- story panel
    py = PLAY
    c.add(f'<rect y="{py}" width="{W}" height="{H - py}" fill="{P["ink"]}"/>',
          f'<path d="M{3 * U} {py + 2 * U}H{W - 3 * U}V{H - 3 * U}H{3 * U}Z" fill="none" stroke="{P["white"]}" stroke-width="{U}" shape-rendering="crispEdges"/>')
    head = [sprite(rows, S.HERO_COLORS, u=6)[0] for rows in (S.HEAD, S.HEAD_BLINK)]
    c.add(f'<rect x="{7 * U}" y="{py + 6 * U}" width="{22 * U}" height="{20 * U}" fill="{P["blue"]}"/>',
          at(c.frames([head[0], head[0], head[0], head[1]], 1.9), 7 * U + 2, py + 6 * U + 14))
    tx = 34 * U
    for k, (company, role, dates, _, _) in enumerate(STAGES):
        start, end = ts[k], (ts[k + 1] if k < 3 else T)
        c.css(tl.switch(f"st{k}", [(start, end)]), f".st{k}{{animation:st{k} {loop}}}")
        rw = measure(role, 20)
        c.add(f'<g class="st{k}"{"" if k == 3 else HIDDEN}>'
              f'{c.text(f"Stage {k + 1} of 4", tx, py + 38, 15, fill="silver")}'
              f'{c.text(company, tx, py + 78, 30)}'
              f'{c.text(role, tx, py + 108, 20, fill="yellow")}{c.text(dates, tx + rw + 22, py + 108, 20, fill="silver")}</g>')
    for k in range(4):                        # progress flags
        x = W - 14 * U - (3 - k) * 9 * U
        c.css(tl.switch(f"pip{k}", [(arrive[k], T)]), f".pip{k}{{animation:pip{k} {loop}}}")
        c.add(at(cells(box(0, 0, 1, 7), "gray") + cells(box(1, 0, 5, 4), "slate") +
                 f'<g class="pip{k}">{cells(box(0, 0, 1, 7), "white")}{cells(box(1, 0, 5, 4), ("red", "orange", "sky", "lime")[k])}</g>', x, py + 20))

    # ---- curtain between loops
    c.css(tl.track("curtain", "opacity", [(0, 1, "steps(4,end)"), (.4, 0, "step-end"), (t_end, 0, "steps(4,end)"), (T, 1)]),
          f".curtain{{animation:curtain {loop}}}")
    c.add(f'<rect class="curtain" width="{W}" height="{PLAY}" fill="{P["ink"]}" opacity="0"/>')
    return c


# --------------------------------------------------------------------------------------
# Player card
# --------------------------------------------------------------------------------------

STATS = [("years", "5+", ["years of", "experience"]), ("party", "6+", ["engineers", "led"]),
         ("items", "29+", ["technologies", "in the bag"]), ("worlds", "11", ["industries", "explored"])]


def stats(compact=False):
    w = 480 if compact else W
    pad, gap = (16, 10) if compact else (24, 12)
    pw = 150 if compact else 184
    cols = 2 if compact else 4
    th = 166 if compact else 216                     # tile height
    rows = len(STATS) // cols
    H = 2 * pad + rows * th + (rows - 1) * gap
    c = Card(w, H, "Player card: 5+ years of experience, 6+ engineers led, 29+ technologies, 11 industries.", bg="ink")
    # portrait
    px, py, ph = pad, pad, H - 2 * pad
    c.add(f'<rect x="{px}" y="{py}" width="{pw}" height="{ph}" fill="{P["blue"]}"/>',
          f'<rect x="{px}" y="{py + ph - 60}" width="{pw}" height="{2 * U}" fill="{c.dither("navy")}"/>',
          f'<rect x="{px}" y="{py + ph - 52}" width="{pw}" height="52" fill="{P["navy"]}"/>')
    f = {k: hero_sprite(k, u=8)[0] for k in ("idle", "blink", "wave", "wave2")}
    c.css(keyframes("breathe", [(0, "transform:translateY(0)"), (50, "transform:translateY(-4px)"), (100, "transform:translateY(0)")]))
    seq = [f["idle"]] * 5 + [f["blink"]] + [f["idle"]] * 3 + [f["wave"], f["wave2"], f["wave"], f["wave2"], f["wave"]] + [f["idle"]] * 2
    c.add(f'<g style="animation:breathe 1.6s steps(2,end) infinite">{at(c.frames(seq, 4.8), px + (pw - 128) / 2, py + ph - 60 - 144 + 8)}</g>')
    c.add(c.text("Player 1", px + pw / 2, py + ph - 20, 15, anchor="middle", fill="yellow"))

    x0 = px + pw + (gap if compact else 20)
    tw = (w - pad - x0 - (cols - 1) * gap) / cols
    c.css(keyframes("rise", [(0, "transform:translateY(12px)"), (100, "transform:translateY(0)")]),
          keyframes("hop", [(0, "transform:translateY(0)"), (88, "transform:translateY(0)"), (94, f"transform:translateY(-{2 * U}px)"), (100, "transform:translateY(0)")]))
    top = 16 if compact else 44                      # where the icon starts inside a tile
    for i, (icon, value, label) in enumerate(STATS):
        x, y = x0 + (i % cols) * (tw + gap), py + (i // cols) * (th + gap)
        rows_, cm = S.ICONS[icon]
        ic, iw, ih = sprite(rows_, cm, u=5)
        tile = (f'<rect width="{n(tw)}" height="{th}" fill="{P["slate"]}"/><rect width="{n(tw)}" height="{U}" fill="{P["gray"]}"/>'
                f'<rect y="{th - U}" width="{n(tw)}" height="{U}" fill="#00000040"/>'
                f'{at(ic, (tw - iw) / 2, top + (36 - ih) / 2)}'
                f'<g style="animation:hop 5.2s steps(4,end) {n(1.2 + i * .28)}s infinite">{c.text(value, tw / 2, top + 88, 40, anchor="middle")}</g>'
                f'{c.text(label[0], tw / 2, top + 114, 15, anchor="middle", fill="silver")}{c.text(label[1], tw / 2, top + 138, 15, anchor="middle", fill="silver")}')
        if compact:
            tile = tile.replace(c.text(label[0], tw / 2, top + 114, 15, anchor="middle", fill="silver") + c.text(label[1], tw / 2, top + 138, 15, anchor="middle", fill="silver"),
                                c.text(label[0], tw / 2, top + 110, 13, anchor="middle", fill="silver") + c.text(label[1], tw / 2, top + 130, 13, anchor="middle", fill="silver"))
        c.add(f'<g transform="translate({n(x)} {n(y)})"><g style="animation:rise .5s {EASE_OUT} {n(.1 + i * .07)}s both">{tile}</g></g>')
    return c


# --------------------------------------------------------------------------------------
# Inventory: the tech stack
# --------------------------------------------------------------------------------------

ITEMS = [
    ("java", "Java", "Backend"), ("spring", "Spring Boot", "Backend"), ("ts", "TypeScript", "Frontend"),
    ("js", "JavaScript", "Frontend"), ("vue", "Vue.js", "Frontend"), ("nuxtjs", "Nuxt", "Frontend"),
    ("react", "React", "Frontend"), ("nextjs", "Next.js", "Frontend"), ("angular", "Angular", "Frontend"),
    ("tailwind", "Tailwind CSS", "Frontend"), ("vite", "Vite", "Frontend"), ("html", "HTML", "Frontend"),
    ("css", "CSS", "Frontend"), ("cs", "C#", "Backend"), ("dotnet", ".NET", "Backend"),
    ("nodejs", "Node.js", "Backend"), ("dart", "Dart", "Mobile"), ("flutter", "Flutter", "Mobile"),
    ("postgres", "PostgreSQL", "Data"), ("mysql", "MySQL", "Data"), ("redis", "Redis", "Data"),
    ("sqlite", "SQLite", "Data"), ("aws", "AWS", "Cloud"), ("kubernetes", "Kubernetes", "Cloud"),
    ("docker", "Docker", "DevOps"), ("githubactions", "GitHub Actions", "DevOps"), ("git", "Git", "DevOps"),
    ("jest", "Jest", "Testing"), ("vitest", "Vitest", "Testing"),
]


def inventory():
    import json
    icons = json.load(open(os.path.join(ROOT, "scripts", "icons.json"), encoding="utf-8"))
    cols, slot, gap = 10, 68, 10
    left = (W - cols * slot - (cols - 1) * gap) // 2
    top, rows = 64, 3
    bar_y = top + rows * (slot + gap) + 6
    H = bar_y + 56 + 24
    c = Card(W, H, "Inventory, 29 technologies: " + ", ".join(i[1] for i in ITEMS) + ".", bg="ink")
    c.add(c.text("Inventory", left, 44, 20, fill="yellow"), c.text("29 items", W - left, 44, 15, fill="silver", anchor="end"))
    total = len(ITEMS) + 1
    step = 1.1
    dur = total * step
    share = 100 / total
    c.css(keyframes("pick", [(0, "transform:scale(1.16)", "step-end"), (share, "transform:scale(1)", "step-end"), (100, "transform:scale(1)")]),
          f".pick{{animation:pick {n(dur)}s linear infinite;transform-box:fill-box;transform-origin:center}}",
          keyframes("lab", [(0, "opacity:1", "step-end"), (share, "opacity:0", "step-end"), (100, "opacity:0")]),
          f".lab{{animation:lab {n(dur)}s linear infinite}}")
    pos = []
    for i in range(total):
        x, y = left + (i % cols) * (slot + gap), top + (i // cols) * (slot + gap)
        pos.append((x, y))
        c.add(f'<path shape-rendering="crispEdges" fill="{P["slate"]}" d="M{x + U} {y}h{slot - 2 * U}v{U}h{U}v{slot - 2 * U}h-{U}v{U}h-{slot - 2 * U}v-{U}h-{U}v-{slot - 2 * U}h{U}z"/>')
        delay = f' style="animation-delay:{n(i * step)}s"'
        if i < len(ITEMS):
            key, name, kind = ITEMS[i]
            c.defs.append(f'<symbol id="i-{key}" viewBox="0 0 256 256">{icons[key]}</symbol>')
            c.add(f'<g class="pick"{delay}><use href="#i-{key}" x="{x + 6}" y="{y + 6}" width="{slot - 12}" height="{slot - 12}"/></g>')
        else:
            name, kind = "Next item", "Always learning"
            c.add(f'<g class="pick"{delay}>{c.text("?", x + slot / 2, y + 48, 30, anchor="middle", fill="gray")}</g>')
        nw = measure(name, 20)
        c.add(f'<g class="lab"{"" if i == 0 else HIDDEN}{delay}>{c.text(name, left + 56, bar_y + 38, 20)}'
              f'{c.text(kind, left + 56 + nw + 20, bar_y + 38, 15, fill="silver")}</g>')
    # info bar and cursor
    c.add(f'<rect x="{left}" y="{bar_y}" width="{W - 2 * left}" height="56" fill="none" stroke="{P["slate"]}" stroke-width="{U}" shape-rendering="crispEdges"/>')
    arrow, _, _ = sprite(["W..", "WW.", "WWW", "WW.", "W.."], {"W": "yellow"})
    c.css(keyframes("nudgex", [(0, "transform:translateX(0)"), (50, f"transform:translateX({U}px)"), (100, "transform:translateX(0)")]))
    c.add(f'<g style="animation:nudgex .7s steps(2,end) infinite">{at(arrow, left + 22, bar_y + 18)}</g>')
    o, k = 6, 16
    corner = f"M{-o} {-o + k}V{-o}H{-o + k}M{slot + o - k} {-o}H{slot + o}V{-o + k}M{slot + o} {slot + o - k}V{slot + o}H{slot + o - k}M{-o + k} {slot + o}H{-o}V{slot + o - k}"
    c.css(keyframes("cursor", [(100 * i / total, f"transform:translate({x}px,{y}px)", "step-end") for i, (x, y) in enumerate(pos)] + [(100, f"transform:translate({pos[0][0]}px,{pos[0][1]}px)")]),
          f".cursor{{animation:cursor {n(dur)}s linear infinite;transform:translate({pos[0][0]}px,{pos[0][1]}px)}}",
          keyframes("blinkc", [(0, "opacity:1"), (50, "opacity:.45"), (100, "opacity:1")]))
    c.add(f'<g class="cursor"><path d="{corner}" fill="none" stroke="{P["yellow"]}" stroke-width="{U}" shape-rendering="crispEdges" style="animation:blinkc .55s step-end infinite"/></g>')
    return c


# --------------------------------------------------------------------------------------
# Buttons and footer
# --------------------------------------------------------------------------------------

def button(label, face, shade, icon=None, title=None, dot=None):
    """A chunky key cap. `icon` is (rows, colours)."""
    pad, h, cap = 22, 60, 20
    ic, iw, ih = sprite(icon[0], icon[1]) if icon else ("", 0, 0)
    inner = (iw + 14 if icon else 0) + (26 if dot else 0) + measure(label, cap)
    w = int(inner + 2 * pad + 3) // 4 * 4
    c = Card(w, h, title or label, bg=face, border="ink")
    c.add(f'<rect y="{h - 3 * U}" width="{w}" height="{3 * U}" fill="{col(shade)}"/>',
          f'<rect x="{U}" y="{U}" width="{w - 2 * U}" height="{U}" fill="#ffffff" opacity=".28"/>')
    x = pad
    c.css(keyframes("bobk", [(0, "transform:translateY(0)"), (50, f"transform:translateY(-{U}px)"), (100, "transform:translateY(0)")]),
          keyframes("blinkd", [(0, "opacity:1"), (50, "opacity:.25"), (100, "opacity:1")]))
    if icon:
        c.add(f'<g style="animation:bobk 1.2s steps(2,end) infinite">{at(ic, x, (h - 3 * U - ih) / 2 + 2)}</g>')
        x += iw + 14
    if dot:
        c.add(f'<rect x="{x}" y="{(h - 3 * U) / 2 - 4}" width="{3 * U}" height="{3 * U}" fill="{col(dot)}" style="animation:blinkd 1.4s step-end infinite"/>')
        x += 26
    c.add(c.text(label, x, 33, cap, shadow=(2, 2, "#00000055")))
    return c


LINKEDIN = (["WW.......", "WW.......", ".........", "WW.WW.WW.", "WW.WWWWWW", "WW.WW..WW", "WW.WW..WW", "WW.WW..WW"], {"W": "white"})
MUG_ICON = (S.MUG, S.MUG_COLORS)
TEA_ICON = (S.TEA, S.TEA_COLORS)


def footer():
    H = 200
    c = Card(W, H, "Thanks for playing. Continue? Say hi on LinkedIn.", bg="navy")
    rnd = random.Random(5)
    c.css(keyframes("tw", [(0, "opacity:1"), (50, "opacity:.15"), (100, "opacity:1")]))
    for i in range(40):
        c.add(f'<rect x="{rnd.randrange(2, 208) * U}" y="{rnd.randrange(2, 34) * U}" width="{U}" height="{U}" fill="{P[rnd.choice(("white", "cyan", "yellow"))]}" '
              f'style="animation:tw {n(rnd.uniform(2, 5))}s steps(3,end) {n(-rnd.uniform(0, 5))}s infinite"/>')
    gy = 39
    c.add(cells(box(0, gy, 210, 1), "lime") + cells(box(0, gy + 1, 210, 2), "green") + cells(box(0, gy + 3, 210, 10), "plum"))
    f = {k: hero_sprite(k)[0] for k in ("wave", "wave2")}
    c.add(at(c.frames([f["wave"], f["wave2"]], .4), 60, (gy - 17) * U))
    for i, (a, b) in enumerate(MATES):
        cm = {**S.HERO_COLORS, "Y": a, "O": b}
        fr = [sprite(S.HERO[k], cm, outline="ink", flip=True)[0] for k in ("idle", "jump")]
        hop = f'<g transform="translate(0 {-3 * U})">{fr[1]}</g>'
        c.add(at(c.frames([fr[0], hop], .5, round(-i * .083, 3)), W - 110 - i * 34, (gy - 17) * U))
    c.add(c.text("Thanks for playing!", 150, 78, 30, fill="yellow", shadow=(4, 4, "ink")),
          f'<g style="animation:prompt 1.3s step-end infinite">{c.text("Continue? Say hi on LinkedIn.", 150, 118, 15)}</g>')
    c.css(keyframes("prompt", [(0, "opacity:1"), (65, "opacity:0"), (100, "opacity:1")]))
    return c


CARDS = {
    "hero": lambda: hero(),
    "hero-mobile": lambda: hero(compact=True),
    "quest": quest,
    "stats": stats,
    "stats-mobile": lambda: stats(compact=True),
    "inventory": inventory,
    "btn-linkedin": lambda: button("Let’s connect", "blue", "navy", icon=LINKEDIN, title="LinkedIn: let's connect"),
    "btn-open": lambda: button("Open to collaborations", "slate", "ink", dot="lime"),
    "btn-coffee": lambda: button("Send a coffee", "orange", "red", icon=MUG_ICON),
    "btn-tea": lambda: button("Send a çay", "red", "plum", icon=TEA_ICON),
    "footer": footer,
}

if __name__ == "__main__":
    for name in sys.argv[1:] or CARDS:
        path = CARDS[name]().save(os.path.join(ASSETS, f"{name}.svg"))
        print(f"{name}: {os.path.getsize(path) / 1024:.1f} KB")
