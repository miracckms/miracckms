"""Draws the pixel activity card from the public contribution graph.

The public graph includes private contributions (as counts) when the profile allows it,
which the GraphQL-based stat services do not see. Standard library only (plus pixel.py next to it).

Usage: python3 scripts/activity.py <github-user> <output.svg>
"""
import datetime as dt
import re
import sys
import urllib.request

USER, OUT = sys.argv[1], sys.argv[2]

import sprites as S
from pixel import EASE_OUT, P, U, Card, at, keyframes, n, sprite


def fetch(url):
    req = urllib.request.Request(url, headers={"User-Agent": "profile-activity-card"})
    with urllib.request.urlopen(req, timeout=30) as r:
        return r.read().decode()


def parse(html):
    dates = dict(re.findall(r'data-date="(\d{4}-\d{2}-\d{2})" id="([^"]+)"', html))
    by_id = {v: k for k, v in dates.items()}
    days = {}
    for cell, label in re.findall(r'<tool-tip[^>]*for="([^"]+)"[^>]*>([^<]*)</tool-tip>', html):
        if cell in by_id:
            m = re.match(r"([\d,]+) contributions?", label)
            days[by_id[cell]] = int(m.group(1).replace(",", "")) if m else 0
    return days


def first_year():
    html = fetch(f"https://github.com/{USER}")
    years = [int(y) for y in re.findall(r'id="year-link-(\d{4})"', html)]
    return min(years) if years else dt.date.today().year - 5


today = dt.date.today()
days = {}
for year in range(first_year(), today.year + 1):
    days.update(parse(fetch(f"https://github.com/users/{USER}/contributions?from={year}-01-01&to={year}-12-31")))
days.update(parse(fetch(f"https://github.com/users/{USER}/contributions")))
days = {dt.date.fromisoformat(k): v for k, v in days.items() if dt.date.fromisoformat(k) <= today}
if not days:
    sys.exit("no contribution data found")

ordered = sorted(days)
total = sum(days.values())
year_ago = today - dt.timedelta(days=365)
last_year = sum(v for d, v in days.items() if d > year_ago)

longest, longest_range, run, run_start = 0, None, 0, None
for d in ordered:
    if days[d] > 0:
        run_start = d if run == 0 else run_start
        run += 1
        if run > longest:
            longest, longest_range = run, (run_start, d)
    else:
        run = 0

current, d = 0, today
if days.get(d, 0) == 0:
    d -= dt.timedelta(days=1)  # today is not over yet
while days.get(d, 0) > 0:
    current += 1
    d -= dt.timedelta(days=1)
current_start = d + dt.timedelta(days=1)

active = sum(1 for d, v in days.items() if d > year_ago and v > 0)
weeks = []
start = today - dt.timedelta(days=7 * 52)
for i in range(52):
    a = start + dt.timedelta(days=7 * i)
    weeks.append(sum(days.get(a + dt.timedelta(days=k), 0) for k in range(1, 8)))


def fmt_date(d):
    return d.strftime("%b %-d, %Y")


def fmt_range(a, b):
    return f"{a.strftime('%b %-d') if a.year == b.year else fmt_date(a)} - {fmt_date(b)}"


def card(compact=False):
    cols = 2 if compact else 4
    W = 480 if compact else 840
    pad, gap, th = (16, 10, 124) if compact else (24, 12, 132)
    rows = 4 // cols
    chart_top = pad + rows * th + (rows - 1) * gap
    H = chart_top + 180
    c = Card(W, H, f"GitHub activity: {total:,} contributions in total, {last_year:,} in the last 12 months, "
                   f"current streak {current} days, longest streak {longest} days.", bg="ink")
    metrics = [
        (f"{total:,}", "Contributions", f"since {ordered[0].year}"),
        (f"{last_year:,}", "Last 12 months", f"{active} active days"),
        (f"{current}", "Current streak", f"{fmt_date(current_start)} - today" if current else "starts today"),
        (f"{longest}", "Longest streak", fmt_range(*longest_range) if longest_range else "-"),
    ]
    tw = (W - 2 * pad - (cols - 1) * gap) / cols
    c.css(keyframes("rise", [(0, "transform:translateY(12px)"), (100, "transform:translateY(0)")]))
    for i, (val, label, sub) in enumerate(metrics):
        tile = (f'<rect width="{n(tw)}" height="{th}" fill="{P["slate"]}"/><rect width="{n(tw)}" height="{U}" fill="{P["gray"]}"/>'
                f'<rect y="{th - U}" width="{n(tw)}" height="{U}" fill="#00000040"/>'
                f'{c.text(val, tw / 2, 58, 30, anchor="middle", fill="yellow")}'
                f'{c.text(label, tw / 2, 90, 15, anchor="middle")}'
                f'{c.text(sub, tw / 2, 114, 11, anchor="middle", fill="silver")}')
        if i == 2 and current:
            flame = [sprite(S.FLAME[k], S.FLAME_COLORS, u=3)[0] for k in ("a", "b")]
            tile += at(c.frames(flame, .28), tw - 30, 12)
        c.add(f'<g transform="translate({n(pad + (i % cols) * (tw + gap))} {pad + (i // cols) * (th + gap)})"><g style="animation:rise .5s {EASE_OUT} {n(.1 + i * .07)}s both">{tile}</g></g>')

    # weekly bars; square-root scale so a few very busy weeks do not flatten the rest of the year
    c.add(c.text("Weekly contributions, last 12 months" if not compact else "Weekly contributions", pad, chart_top + 40, 15, fill="silver"))
    updated = dt.datetime.now(dt.timezone.utc).strftime("%b %-d, %Y")
    c.add(c.text(f"Updated {updated}", W - pad, chart_top + 40, 11, fill="gray", anchor="end"))
    top, base = chart_top + 56, chart_top + 156
    step = (W - 2 * pad) / len(weeks)
    bw = int(step * .8)
    peak = max(weeks) ** .5 or 1
    c.css(keyframes("sweep", [(0, "opacity:.35"), (3, "opacity:1"), (9, "opacity:.35"), (100, "opacity:.35")]),
          keyframes("now", [(0, "opacity:1"), (50, "opacity:.35"), (100, "opacity:1")]))
    for i, v in enumerate(weeks):
        x = pad + i * step
        level = v ** .5 / peak
        h = max(2 * U, round(level * (base - top) / U) * U) if v else U
        last = i == len(weeks) - 1
        tone = "slate" if not v else "yellow" if last else "blue" if level < .34 else "sky" if level < .67 else "cyan"
        blink = ' style="animation:now 1.1s step-end infinite"' if last and v else ""
        c.add(f'<rect x="{n(x)}" y="{base - h}" width="{bw}" height="{h}" fill="{P[tone]}"{blink}/>')
        if v:  # a light runs along the tops of the bars
            c.add(f'<rect x="{n(x)}" y="{base - h}" width="{bw}" height="{U}" fill="#ffffff" opacity=".35" '
                  f'style="animation:sweep 5.2s steps(6,end) {n(1 + i * .045)}s infinite"/>')
    return c


card().save(OUT)
card(compact=True).save(OUT.replace(".svg", "-mobile.svg"))
print(f"total={total} last_year={last_year} current={current} longest={longest} days={len(days)}")
