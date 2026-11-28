"""The coffee-or-çay game on the profile. Standard library only.

Visitors open a pre-filled issue; the Fuel workflow runs this script, which updates
data/fuel.json, redraws assets/fuel.svg and writes the reply for the issue.

  python3 scripts/fuel.py render                       redraw the card (energy drains over time)
  python3 scripts/fuel.py pour "<issue title>" "<login>" <out-dir>
"""
import datetime as dt
import json
import os
import re
import sys

import sprites as S
from pixel import P, U, Card, at, box, cells, disc, keyframes, measure, n, sprite

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA = os.path.join(ROOT, "data", "fuel.json")
CARD = os.path.join(ROOT, "assets", "fuel.svg")
CARD_MOBILE = os.path.join(ROOT, "assets", "fuel-mobile.svg")

PER_DRINK = 25          # energy per cup
DRAIN_PER_HOUR = 3      # a full tank lasts about a day and a half
COOLDOWN = 5 * 60       # seconds between cups from the same person
KINDS = {"coffee": "coffee", "tea": "tea", "cay": "tea", "çay": "tea"}
LOGIN = re.compile(r"[A-Za-z0-9](?:[A-Za-z0-9_-]{0,38})")
MOODS = [(10, "asleep", "Out of fuel. Zzz..."), (50, "coding", "Coding steadily"),
         (85, "zone", "In the zone"), (101, "fire", "On fire, shipping!")]


def now():
    return dt.datetime.now(dt.timezone.utc)


def load():
    if os.path.exists(DATA):
        with open(DATA, encoding="utf-8") as fh:
            return json.load(fh)
    return {"coffee": 0, "tea": 0, "energy": 0, "updated": now().isoformat(), "recent": [], "top": {}}


def energy_at(state, when):
    hours = (when - dt.datetime.fromisoformat(state["updated"])).total_seconds() / 3600
    return max(0.0, min(100.0, state["energy"] - max(0.0, hours) * DRAIN_PER_HOUR))


def mood(energy):
    return next((key, text) for limit, key, text in MOODS if energy < limit)


def shown(energy):
    """Energy as drawn: rounded to 5 so the card only changes when it visibly should."""
    return int(round(energy / 5) * 5)


# ---------------------------------------------------------------------------------- drawing

def render(state, when=None, compact=False):
    energy = shown(energy_at(state, when or now()))
    key, mood_text = mood(energy)
    W, H = (480, 516) if compact else (840, 300)
    c = Card(W, H, f"Fuel the next commit. Energy {energy}%. Coffee {state['coffee']}, çay {state['tea']}. {mood_text}", bg="ink")

    # ---- the room
    RW, RH = (W, 264) if compact else (400, H)
    shift = (RW - 400) // 2                      # the room is drawn 400 wide; centre it when there is more space
    c.add(f'<rect width="{RW}" height="{RH}" fill="{P["navy"]}"/>',
          f'<rect y="{60 * U}" width="{RW}" height="{RH - 60 * U}" fill="{P["plum"]}"/>',
          f'<rect y="{60 * U}" width="{RW}" height="{U}" fill="{P["red"]}"/>',
          f'<g transform="translate({shift} 0)">')
    # window
    c.add(cells(box(8, 8, 30, 24), "ink") + cells(box(9, 9, 28, 22), "blue") + cells(disc(29, 16, 4), "white") + cells(disc(31, 15, 3.4), "blue") +
          cells({(13, 13), (19, 24), (24, 11), (15, 21), (33, 26)}, "cyan") + cells(box(22, 9, 1, 22) | box(9, 20, 28, 1), "ink") + cells(box(7, 32, 32, 1), "slate"))
    # desk, monitor
    c.add(cells(box(48, 46, 46, 2), "orange") + cells(box(50, 48, 2, 12) | box(90, 48, 2, 12), "red") + cells(box(48, 48, 46, 1), "red"))
    c.add(cells(box(66, 26, 24, 17), "ink") + cells(box(76, 43, 4, 2) | box(72, 45, 12, 1), "slate"))
    awake = key != "asleep"
    c.add(cells(box(67, 27, 22, 15), "slate" if awake else "#20253a"))
    if awake:
        def code(seed):
            out = {}
            for row in range(6):
                v = (seed * 7 + row * 13) % 11
                out.setdefault(("lime", "cyan", "yellow", "white")[(row + seed) % 4], set()).update(box(69 + (row % 3) * 2, 29 + row * 2, 6 + v, 1))
            return "".join(cells(v, k) for k, v in out.items())
        speed = {"coding": 1.2, "zone": .7, "fire": .4}[key]
        c.add(c.frames([code(1), code(2), code(3), code(4)], speed))
        c.add(cells(box(60, 44, 14, 2), "silver") + cells(box(60, 45, 14, 1), "gray"))   # keyboard
    # cups on the desk
    mug, mw, mh = sprite(S.MUG, S.MUG_COLORS, u=3, outline="ink")
    tea, tw_, th = sprite(S.TEA, S.TEA_COLORS, u=3, outline="ink")
    c.add(at(tea, 54 * U + 2, 46 * U - th + 3), at(mug, 85 * U, 46 * U - mh + 3))
    if awake:
        steam = [sprite(S.STEAM[k], {"S": "silver"}, u=3)[0] for k in ("a", "b")]
        c.add(at(c.frames(steam, .9), 85 * U + 8, 46 * U - mh - 12, extra=' opacity=".8"'))
    # chair and developer
    c.add(cells(box(36, 38, 2, 16) | box(36, 52, 14, 2) | box(42, 54, 2, 6) | box(38, 59, 10, 1), "slate"))
    plain = {**S.HERO_COLORS, "G": "yellow", "C": "yellow"}
    def seated(name):
        rows = [r.replace("G", ".").replace("C", ".") for r in S.HERO[name]]
        return sprite(rows, plain, outline="ink")[0]
    hx, hy = 37 * U, 35 * U
    if awake:
        speed = {"coding": .34, "zone": .22, "fire": .14}[key]
        c.add(at(c.frames([seated("sit1"), seated("sit2")], speed), hx, hy))
    else:
        c.add(at(seated("sleep"), hx, hy))
        c.css(keyframes("zzz", [(0, "opacity:0;transform:translate(0,0)"), (20, "opacity:1;transform:translate(0,0)"),
                                (100, f"opacity:0;transform:translate({5 * U}px,-{9 * U}px)")]))
        for i in range(3):
            c.add(f'<g style="animation:zzz 2.7s steps(9,end) {n(i * .9)}s infinite" opacity="{1 if i == 0 else 0}">{c.text("z", hx + 60 + i * 4, hy - 4, 15 + i * 2)}</g>')
    if key in ("zone", "fire"):
        spark = sprite(S.SPARK_SMALL, {"W": "white", "Y": "yellow"})[0]
        c.css(keyframes("tw", [(0, "opacity:1"), (50, "opacity:0"), (100, "opacity:1")]))
        for i, (x, y) in enumerate(((62, 22), (92, 30), (58, 36), (95, 20))):
            c.add(f'<g style="animation:tw {n(.6 + i * .17)}s step-end {n(-i * .2)}s infinite">{at(spark, x * U, y * U)}</g>')
    if key == "fire":
        flame = [sprite(S.FLAME[k], S.FLAME_COLORS)[0] for k in ("a", "b")]
        c.add(at(c.frames(flame, .24), 68 * U, 20 * U), at(c.frames(flame, .24, .12), 82 * U, 20 * U))

    c.add("</g>")

    # ---- the panel
    x0, x1 = (28, W - 28) if compact else (RW + 28, W - 32)
    pw = x1 - x0
    if compact:
        c.add(f'<g transform="translate(0 {RH + 6})">')
    c.add(c.text("Fuel the next commit", x0, 50 if not compact else 34, 20, fill="yellow"))
    c.add(c.text(mood_text, x0, 82 if not compact else 64, 15, fill="silver"))
    # energy
    ey = 100 if compact else 124
    c.add(c.text("Energy", x0, ey, 15), c.text(f"{energy}%", x1, ey, 15, anchor="end"))
    seg_gap, segs = U, 10
    sw = (pw - (segs - 1) * seg_gap) / segs
    lit = -(-energy // 10)
    tone = "red" if energy < 30 else "yellow" if energy < 60 else "lime"
    c.css(keyframes("seg", [(0, "opacity:.25"), (100, "opacity:1")]),
          keyframes("low", [(0, "opacity:1"), (50, "opacity:.3"), (100, "opacity:1")]))
    for i in range(segs):
        x = x0 + i * (sw + seg_gap)
        on = i < lit
        style = f' style="animation:seg .2s steps(2,end) {n(.3 + i * .05)}s both"' if on else ""
        c.add(f'<rect x="{n(x)}" y="{ey + 12}" width="{n(sw)}" height="24" fill="{P[tone] if on else P["slate"]}"{style}/>')
    if energy == 0:
        c.add(f'<rect x="{n(x0)}" y="{ey + 12}" width="{n(sw)}" height="24" fill="{P["red"]}" style="animation:low 1s step-end infinite" opacity=".6"/>')
    # coffee against çay
    coffee, teas = state["coffee"], state["tea"]
    vy = 162 if compact else 202
    c.add(c.text(f"Coffee {coffee}", x0, vy, 15, fill="orange"), c.text(f"Çay {teas}", x1, vy, 15, fill="#f08f9a", anchor="end"))
    total = coffee + teas
    c.add(f'<rect x="{x0}" y="{vy + 12}" width="{pw}" height="16" fill="{P["slate"]}"/>')
    if total:
        cw = round(pw * coffee / total / U) * U
        c.add(f'<rect x="{x0}" y="{vy + 12}" width="{cw}" height="16" fill="{P["orange"]}"/>',
              f'<rect x="{x0 + cw}" y="{vy + 12}" width="{pw - cw}" height="16" fill="{P["red"]}"/>',
              f'<rect x="{x0 + cw - U // 2}" y="{vy + 8}" width="{U}" height="24" fill="{P["white"]}"/>')
    # latest visitors
    names = [r["login"] if len(r["login"]) <= 14 else r["login"][:12] + ".." for r in state["recent"][:3]]
    line = "Latest: " + ", ".join(names) if names else "Be the first to send one"
    while names and measure(line, 15) > pw:
        names = names[:-1]
        line = "Latest: " + ", ".join(names) + " ..."
    c.add(c.text(line, x0, 266 if not compact else 222, 15, fill="silver"))
    if compact:
        c.add("</g>")
    return c


# ---------------------------------------------------------------------------------- playing

def pour(title, login, state, when):
    """Returns (changed, reply markdown, commit message)."""
    m = re.fullmatch(r"\s*fuel\s*:\s*(\S+)\s*", title.lower())
    kind = KINDS.get(m.group(1)) if m else None
    if not kind:
        return False, "That is not a drink I know. Use the coffee or çay button on the profile and leave the title as it is.", ""
    if not LOGIN.fullmatch(login):
        return False, "Only people can send drinks.", ""
    for r in state["recent"]:
        if r["login"] == login and (when - dt.datetime.fromisoformat(r["at"])).total_seconds() < COOLDOWN:
            return False, f"Easy, **{login}**! One cup every five minutes. Come back in a bit.", ""
    state["energy"] = round(min(100.0, energy_at(state, when) + PER_DRINK), 2)
    state["updated"] = when.isoformat()
    state[kind] += 1
    state["top"][login] = state["top"].get(login, 0) + 1
    state["recent"] = ([{"login": login, "kind": kind, "at": when.isoformat()}] + state["recent"])[:20]
    word = "coffee" if kind == "coffee" else "çay"
    energy = shown(state["energy"])
    top = sorted(state["top"].items(), key=lambda kv: (-kv[1], kv[0].lower()))[:5]
    board = "\n".join(f"{i + 1}. `{name}` · {cnt}" for i, (name, cnt) in enumerate(top))
    reply = (f"{'☕' if kind == 'coffee' else '🍵'} Thanks, **{login}**! Your {word} is on the desk.\n\n"
             f"**Energy:** {energy}% ({mood(energy)[1].rstrip('.')})\n"
             f"**Score:** coffee {state['coffee']} · çay {state['tea']}\n\n"
             f"**Top fuelers**\n{board}\n\n"
             "The card on the profile catches up within a few minutes, GitHub caches images for a while.")
    return True, reply, f"Fuel: {word} from {login}"


def draw(state, when):
    render(state, when).save(CARD)
    render(state, when, compact=True).save(CARD_MOBILE)


def main(argv):
    state = load()
    if argv[:1] == ["render"]:
        draw(state, now())
        return 0
    if argv[:1] == ["pour"] and len(argv) == 4:
        when = now()
        changed, reply, message = pour(argv[1], argv[2], state, when)
        if changed:
            os.makedirs(os.path.dirname(DATA), exist_ok=True)
            with open(DATA, "w", encoding="utf-8") as fh:
                json.dump(state, fh, ensure_ascii=False, indent=1)
                fh.write("\n")
            draw(state, when)
        os.makedirs(argv[3], exist_ok=True)
        with open(os.path.join(argv[3], "reply.md"), "w", encoding="utf-8") as fh:
            fh.write(reply + "\n")
        with open(os.path.join(argv[3], "commit.txt"), "w", encoding="utf-8") as fh:
            fh.write(message + "\n")
        return 0
    print(__doc__)
    return 2


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
