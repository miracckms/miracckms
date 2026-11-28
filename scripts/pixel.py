"""Drawing kit shared by the profile card generators. Standard library only.

Text is drawn from glyph outlines in font.json (see tools/extract_font.py), so every card
looks the same on every device and nothing is loaded from outside the SVG.
"""
import json
import os

HERE = os.path.dirname(os.path.abspath(__file__))
FONT = json.load(open(os.path.join(HERE, "font.json"), encoding="utf-8"))
U = 4  # one art pixel, in SVG units

# Sweetie 16 by GrafxKid
P = {
    "ink": "#1a1c2c", "plum": "#5d275d", "red": "#b13e53", "orange": "#ef7d57",
    "yellow": "#ffcd75", "lime": "#a7f070", "green": "#38b764", "teal": "#257179",
    "navy": "#29366f", "blue": "#3b5dc9", "sky": "#41a6f6", "cyan": "#73eff7",
    "white": "#f4f4f4", "silver": "#94b0c2", "gray": "#566c86", "slate": "#333c57",
}

HIDDEN = ' opacity="0"'   # for groups that only show while their animation says so
EASE_OUT = "cubic-bezier(.23,1,.32,1)"
EASE_IN_OUT = "cubic-bezier(.77,0,.175,1)"


def col(c):
    return P.get(c, c)


def n(v):
    """Short number for SVG attributes."""
    s = f"{v:.2f}".rstrip("0").rstrip(".")
    return "0" if s in ("-0", "") else s


def measure(s, cap, font="body"):
    f = FONT[font]
    return sum(f["glyphs"].get(ch, f["glyphs"][" "])[0] for ch in s) * cap / f["cap"]


def rects_path(cells, u=U):
    """Merge a set of (x, y) cells into one path: horizontal runs, stacked when they line up."""
    runs = {}
    for y in sorted({c[1] for c in cells}):
        xs = sorted(c[0] for c in cells if c[1] == y)
        start = prev = xs[0]
        for x in xs[1:] + [None]:
            if x is None or x != prev + 1:
                runs.setdefault((start, prev - start + 1), []).append(y)
                start = x
            prev = x
    d = []
    for (x, w), ys in sorted(runs.items()):
        y0 = prevy = ys[0]
        for y in ys[1:] + [None]:
            if y is None or y != prevy + 1:
                d.append(f"M{x * u} {y0 * u}h{w * u}v{(prevy - y0 + 1) * u}h{-w * u}z")
                y0 = y
            prevy = y
    return "".join(d)


def sprite(rows, colors, u=U, outline=None, flip=False):
    """Pixel sprite from text rows. '.' and ' ' are empty. Returns (svg, width, height) in SVG units."""
    rows = [r.rstrip("\n") for r in rows]
    w = max(len(r) for r in rows)
    grid = [list(r.ljust(w, ".").replace(" ", ".")) for r in rows]
    if flip:
        grid = [r[::-1] for r in grid]
    if outline:
        h = len(grid)
        padded = [["."] * (w + 2)] + [["."] + r + ["."] for r in grid] + [["."] * (w + 2)]
        for y in range(h + 2):
            for x in range(w + 2):
                if padded[y][x] != ".":
                    continue
                for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                    xx, yy = x + dx, y + dy
                    if 0 <= xx < w + 2 and 0 <= yy < h + 2 and padded[yy][xx] not in (".", "\0"):
                        padded[y][x] = "\0"
                        break
        grid, w = padded, w + 2
    by = {}
    for y, r in enumerate(grid):
        for x, ch in enumerate(r):
            if ch != ".":
                by.setdefault(ch, set()).add((x, y))
    parts = []
    for ch, cells in by.items():
        c = col(outline) if ch == "\0" else col(colors[ch])
        parts.append(f'<path fill="{c}" d="{rects_path(cells, u)}"/>')
    return f'<g shape-rendering="crispEdges">{"".join(parts)}</g>', w * u, len(grid) * u


def keyframes(name, stops):
    """stops: (percent, declarations[, timing]). Returns an @keyframes rule."""
    out = []
    for s in stops:
        pct, decl = s[0], s[1]
        timing = f"animation-timing-function:{s[2]};" if len(s) > 2 and s[2] else ""
        out.append(f"{n(pct)}%{{{decl};{timing}}}".replace(";;", ";"))
    return f"@keyframes {name}{{{''.join(out)}}}"


def frame_path(w, h, u=U):
    a, b = u, 3 * u
    pts = [(b, 0), (w - b, 0), (w - b, a), (w - a, a), (w - a, b), (w, b), (w, h - b), (w - a, h - b),
           (w - a, h - a), (w - b, h - a), (w - b, h), (b, h), (b, h - a), (a, h - a), (a, h - b),
           (0, h - b), (0, b), (a, b), (a, a), (b, a)]
    return "M" + "L".join(f"{x} {y}" for x, y in pts) + "Z"


class Card:
    def __init__(self, w, h, title, bg="ink", border="ink"):
        self.w, self.h, self.title, self.bg, self.border = w, h, title, bg, border
        self.defs, self.styles, self.body, self.glyphs = [], [], [], {}
        self._uid = 0
        self._flip = {}

    def uid(self, prefix="k"):
        self._uid += 1
        return f"{prefix}{self._uid}"

    def css(self, *rules):
        self.styles.extend(rules)

    def add(self, *parts):
        self.body.extend(parts)

    def text(self, s, x, y, cap, font="body", fill="white", anchor="start", shadow=None, attrs=""):
        """Text with capital height `cap`, baseline at y. `shadow` is (dx, dy, colour)."""
        f = FONT[font]
        k = cap / f["cap"]
        uses, cx = [], 0
        for ch in s:
            g = f["glyphs"].get(ch)
            if g is None:
                raise KeyError(f"glyph {ch!r} missing from font {font!r}; add it in tools/extract_font.py")
            if g[1]:
                gid = f"{font[:2]}{ord(ch):x}"
                self.glyphs[gid] = g[1]
                uses.append(f'<use href="#{gid}" x="{cx}"/>' if cx else f'<use href="#{gid}"/>')
            cx += g[0]
        width = cx * k
        x0 = x - (width if anchor == "end" else width / 2 if anchor == "middle" else 0)
        run = "".join(uses)
        out = ""
        if shadow:
            dx, dy, sc = shadow
            out += f'<g transform="translate({n(x0 + dx)} {n(y + dy)}) scale({round(k, 5)})" fill="{col(sc)}">{run}</g>'
        out += f'<g transform="translate({n(x0)} {n(y)}) scale({round(k, 5)})" fill="{col(fill)}"{attrs}>{run}</g>'
        return out

    def letters(self, s, x, y, cap, font="body", anchor="start"):
        """Per-character pieces for staggered motion: list of (x, width, char)."""
        f = FONT[font]
        k = cap / f["cap"]
        total = measure(s, cap, font)
        cx = x - (total if anchor == "end" else total / 2 if anchor == "middle" else 0)
        out = []
        for ch in s:
            adv = f["glyphs"][ch][0] * k
            if ch != " ":
                out.append((cx, adv, ch))
            cx += adv
        return out

    def dither(self, color):
        """Checkerboard fill for the strips between colour bands."""
        pid = "d" + col(color).lstrip("#")
        rule = (f'<pattern id="{pid}" width="{2 * U}" height="{2 * U}" patternUnits="userSpaceOnUse">'
                f'<path fill="{col(color)}" d="M0 0h{U}v{U}h-{U}zM{U} {U}h{U}v{U}h-{U}z"/></pattern>')
        if rule not in self.defs:
            self.defs.append(rule)
        return f"url(#{pid})"

    def frames(self, svgs, dur, delay=0):
        """Flip book: show each svg in turn. Without animation only the first one shows."""
        cnt = len(svgs)
        key = (cnt, dur, delay)
        if key not in self._flip:
            k = self._flip[key] = self.uid("f")
            for i in range(cnt):
                a, b = 100 * i / cnt, 100 * (i + 1) / cnt
                stops = [(0, "opacity:0")] if i else []
                stops += [(a, "opacity:1"), (b, "opacity:0")] if b < 100 else [(a, "opacity:1"), (100, "opacity:1")]
                self.css(keyframes(f"{k}{i}", stops),
                         f".{k}{i}{{animation:{k}{i} {n(dur)}s step-end {n(delay)}s infinite}}")
        k = self._flip[key]
        return "".join(f'<g class="{k}{i}"{"" if i == 0 else HIDDEN}>{s}</g>' for i, s in enumerate(svgs))

    def svg(self):
        path = frame_path(self.w, self.h)
        glyphs = "".join(f'<path id="{g}" d="{d}"/>' for g, d in sorted(self.glyphs.items()))
        style = "".join(self.styles) + "@media (prefers-reduced-motion:reduce){*{animation:none!important}}"
        title = self.title.replace("&", "&amp;").replace("<", "&lt;")
        return (
            f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {self.w} {self.h}" width="{self.w}" height="{self.h}" role="img" aria-label="{title.replace(chr(34), "&quot;")}">'
            f"<title>{title}</title>"
            f'<defs><clipPath id="card"><path d="{path}"/></clipPath>{glyphs}{"".join(self.defs)}</defs>'
            f"<style>{style}</style>"
            f'<g clip-path="url(#card)"><rect width="{self.w}" height="{self.h}" fill="{col(self.bg)}"/>{"".join(self.body)}</g>'
            f'<path d="{path}" fill="none" stroke="{col(self.border)}" stroke-width="{2 * U}" clip-path="url(#card)"/>'
            "</svg>\n"
        )

    def save(self, path):
        os.makedirs(os.path.dirname(path) or ".", exist_ok=True)
        with open(path, "w", encoding="utf-8") as fh:
            fh.write(self.svg())
        return path


def at(svg, x, y, cls="", extra=""):
    """Place svg at x, y. The class goes on an inner group: a CSS transform would replace the attribute."""
    inner = f'<g class="{cls}"{extra}>{svg}</g>' if cls or extra else svg
    return f'<g transform="translate({n(x)} {n(y)})">{inner}</g>'


def disc(cx, cy, r):
    """Cells of a pixel circle, in art pixels."""
    return {(x, y) for x in range(int(cx - r) - 1, int(cx + r) + 2) for y in range(int(cy - r) - 1, int(cy + r) + 2)
            if (x + .5 - cx) ** 2 + (y + .5 - cy) ** 2 <= r * r}


def box(x, y, w, h):
    return {(xx, yy) for xx in range(x, x + w) for yy in range(y, y + h)}


def cells(cellset, fill, u=U, extra=""):
    return f'<path shape-rendering="crispEdges" fill="{col(fill)}" d="{rects_path(cellset, u)}"{extra}/>' if cellset else ""


class Timeline:
    """Turns times in seconds into keyframe stops for one looping animation of length T."""

    def __init__(self, total):
        self.T = total

    def p(self, t):
        return max(0.0, min(100.0, 100 * t / self.T))

    def switch(self, name, intervals):
        """Opacity 1 inside the (start, end) intervals, 0 outside, with hard cuts."""
        marks = {0.0: 0}
        for a, b in sorted(intervals):
            marks[round(self.p(a), 3)] = 1
            if self.p(b) < 100:
                marks[round(self.p(b), 3)] = 0
        pts = sorted(marks.items())
        pts.append((100, pts[-1][1]))
        return keyframes(name, [(pct, f"opacity:{v}", "step-end") for pct, v in pts])

    def track(self, name, prop, points):
        """points: (seconds, value[, timing]) -> keyframes for one property."""
        return keyframes(name, [(self.p(pt[0]), f"{prop}:{pt[1]}", pt[2] if len(pt) > 2 else None) for pt in points])
