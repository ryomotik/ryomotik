"""Builds the profile graphics in assets/.

All text is converted to outlines, so it looks the same on every device.
Setup:  npm i --prefix /tmp/f @fontsource/saira-semi-condensed @fontsource/noto-sans-jp && pip install fonttools
Run:    python tools/build_assets.py /tmp/f/node_modules/@fontsource
"""
import math, random, sys
from pathlib import Path
from fontTools.ttLib import TTFont
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen

FONTS = Path(sys.argv[1])
OUT = Path(__file__).resolve().parent.parent / "assets"

# Edit these and re-run
NAME = "Ryomotik"
STATUS = [("Class", "Solo player"), ("Unique skill", "Dual Blades"),
          ("Right hand", "Elucidator"), ("Left hand", "Dark Repulser"),
          ("Armor", "Coat of Midnight")]
SKILLS = [
    ("skills-1", [("Starburst Stream", "Luau, Roblox engine", 1000),
                  ("The Eclipse", "Reverse engineering", 960),
                  ("Vorpal Strike", "C++, low-level memory", 920)]),
    ("skills-2", [("Horizontal Square", "Automation, schedulers", 980),
                  ("Searching", "Python, Discord webhooks", 1000),
                  ("Battle Healing", "Coroutines, error handling", 1000)]),
]
RELICS = [
    ("relic-sword", "SwordLootMonarch", "Divine object",
     ["Stage-clearing autofarm with path", "locking and its own neon UI"], "sword"),
    ("relic-dino", "Ride a Dino", "Dungeon relic",
     ["Collects rewards the moment they", "drop, then runs the loop again"], "claw"),
]

# Palette: SAO menu greys, its orange selection colour, HP green, dusk sky
INK, PANEL, HEAD, LINE = "#1B1E2B", "#262A3A", "#343950", "#474D68"
WHITE, MUTE, ORANGE, GREEN = "#F4F5FA", "#AEB4CC", "#F2A33A", "#9BD64B"

_f = {}
def font(w, jp=False):
    k = (w, jp)
    if k not in _f:
        n = "noto-sans-jp/files/noto-sans-jp-japanese" if jp else "saira-semi-condensed/files/saira-semi-condensed-latin"
        t = TTFont(FONTS / f"{n}-{w}-normal.woff")
        _f[k] = (t, t.getGlyphSet(), t.getBestCmap(), t["head"].unitsPerEm)
    return _f[k]

def text(s, x, y, size, fill=WHITE, w=500, anchor="start", track=0, attrs=""):
    run, adv = [], 0
    for ch in s:
        f = font(w)
        if ord(ch) not in f[2]:
            f = font(w, True)
        _, gs, cmap, upm = f
        g = cmap[ord(ch)]
        k = size / upm
        run.append((gs, g, k, adv))
        adv += gs[g].width * k + track
    adv -= track
    x -= {"start": 0, "middle": adv / 2, "end": adv}[anchor]
    d = ""
    for gs, g, k, off in run:
        p = SVGPathPen(gs, ntos=lambda v: f"{v:.1f}".rstrip("0").rstrip("."))
        gs[g].draw(TransformPen(p, (k, 0, 0, -k, x + off, y)))
        d += p.getCommands()
    text.width = adv
    return f'<path d="{d}" fill="{fill}" {attrs}/>'

def save(name, w, h, body, css="", label="", gap=0):
    # gap: transparent strip below, separates the windows when they stack on a phone
    css += "@media (prefers-reduced-motion:reduce){*{animation:none!important}}"
    (OUT / f"{name}.svg").write_text(
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h+gap}" width="{w}" height="{h+gap}" role="img">'
        f"<title>{label}</title><style>{css}</style>{body}</svg>\n", encoding="utf-8")

W, H = 415, 227  # matches the GIF's proportions, two fit side by side

def window(title, h=H):
    """An SAO menu window: header strip, body, orange selection notch."""
    return (f'<rect x=".5" y=".5" width="{W-1}" height="{h-1}" rx="5" fill="{PANEL}" stroke="{LINE}"/>'
            f'<path d="M1 42V5.500a4.500 4.500 0 0 1 4.500-4.500H{W-5.5}a4.500 4.500 0 0 1 4.500 4.500V42Z" fill="{HEAD}"/>'
            f'<path d="M1 42V5.500a4.500 4.500 0 0 1 4.500-4.500H7V42Z" fill="{ORANGE}"/>'
            + text(title, 22, 28, 19, w=600))

def hero():
    w, h = 846, 380
    rnd = random.Random(100)
    b = ('<defs><linearGradient id="s" x2="0" y2="1"><stop stop-color="#151a38"/><stop offset=".45" stop-color="#4a4780"/>'
         '<stop offset=".78" stop-color="#b57f9f"/><stop offset="1" stop-color="#f0b184"/></linearGradient>'
         '<radialGradient id="g"><stop stop-color="#ffe3b8" stop-opacity=".85"/><stop offset="1" stop-color="#ffc58f" stop-opacity="0"/></radialGradient>'
         f'<clipPath id="r"><rect width="{w}" height="{h}" rx="8"/></clipPath>'
         '<linearGradient id="c" x2="1"><stop stop-color="#2b2a52"/><stop offset=".6" stop-color="#454071"/><stop offset="1" stop-color="#b98396"/></linearGradient>'
         '<linearGradient id="hp" x2="0" y2="1"><stop stop-color="#c4ec79"/><stop offset="1" stop-color="#7fbd34"/></linearGradient></defs>'
         f'<g clip-path="url(#r)"><rect width="{w}" height="{h}" fill="url(#s)"/>')
    for i in range(70):
        x, y = rnd.uniform(0, w), rnd.uniform(0, 170)
        b += f'<circle cx="{x:.0f}" cy="{y:.0f}" r="{rnd.uniform(.5,1.3):.1f}" fill="#fff" opacity="{(1-y/190)*rnd.uniform(.4,1):.2f}"/>'
    b += '<ellipse cx="640" cy="330" rx="330" ry="170" fill="url(#g)"/>'
    # Aincrad: stacked floors, widest just below the middle, tapering spire and rock underside
    cx = 640
    c = ""
    floors = 19
    # bottom floor first, so each floor sits on top of the one below it
    for i in reversed(range(floors)):
        t = i / (floors - 1)
        r = 13 + 122 * math.sin(min(t / .74, 1) * math.pi / 2) ** 1.15
        if t > .74:
            r *= 1 - (t - .74) * 1.25
        y = 84 + i * 10.6
        e = r * .085 + 1
        c += f'<path d="M{cx-r:.1f} {y:.1f}v7.500a{r:.1f} {e:.1f} 0 0 0 {2*r:.1f} 0v-7.500Z" fill="url(#c)"/>'
        c += f'<ellipse cx="{cx}" cy="{y:.1f}" rx="{r:.1f}" ry="{e:.1f}" fill="#6f6595"/>'
        c += f'<path d="M{cx+r*.25:.1f} {y+e*.97:.1f}A{r:.1f} {e:.1f} 0 0 0 {cx+r:.1f} {y:.1f}" fill="none" stroke="#ffd3a6" stroke-width="1.200"/>'
        for _ in range(int(r / 9)):
            a = rnd.uniform(-.88, .88)
            c += f'<rect x="{cx+a*r:.1f}" y="{y+e*math.sqrt(1-a*a)+2.2:.1f}" width="1.800" height="2.800" fill="#ffd58c" opacity="{rnd.uniform(.4,1):.2f}"/>'
    # Ruby Palace on top
    c += (f'<path d="M{cx} 26l4 32h5l2-12 3 12v28h-28v-28l3-12 2 12h5Z" fill="#3a2c5a"/>'
         f'<path d="M{cx} 26l4 32h5l2-12 3 12v28h-14Z" fill="#a8506f"/>')
    yb = 84 + (floors - 1) * 10.6 + 8
    rb = (13 + 122) * (1 - .26 * 1.25)
    c = (f'<path d="M{cx-rb+2:.0f} {yb-4:.0f}l18 20 10-5 14 24 13-9 14 31 12-28 14 12 10-21 13 6 {2*rb-122:.0f}-30Z" fill="#37345f"/>') + c
    b += f'<g class="castle">{c}</g>'
    def cloud(y, col, op, seed, amp):
        q = random.Random(seed); x = -40; d = f"M-40 {h}V{y}"
        while x < w + 40:
            s = q.uniform(45, 105); d += f"q{s/2:.0f} {-q.uniform(.4,1)*amp:.0f} {s:.0f} 0"; x += s
        return f'<path d="{d}V{h}Z" fill="{col}" opacity="{op}"/>'
    b += cloud(334, "#e9b3a4", .55, 3, 46) + cloud(352, "#8d6d97", .8, 8, 40) + cloud(370, "#37335f", 1, 5, 34)
    # Name, cut by two sword strokes
    size = 104
    word = text(NAME, 40, 190, size, w=700)
    tw = text.width
    x0, x1 = 24, 40 + tw + 24
    ya, yb2 = 178, 132
    b += (f'<clipPath id="u"><path d="M0 0H{w}V{yb2-1.5}H{x1}L{x0} {ya-1.5}H0Z"/></clipPath>'
          f'<clipPath id="d"><path d="M0 {h}H{w}V{yb2+1.5}H{x1}L{x0} {ya+1.5}H0Z"/></clipPath>'
          f'<g clip-path="url(#u)"><g class="up">{word}</g></g><g clip-path="url(#d)"><g class="dn">{word}</g></g>'
          f'<path class="cut" pathLength="1" d="M{x0-10} {ya+1.8:.0f}L{x1+20:.0f} {yb2-2}" stroke="#bff3ff" stroke-width="2" stroke-linecap="round"/>')
    b += text("黒の剣士", 43, 236, 22, w=500, track=5)
    b += text("The Black Swordsman", 43 + text.width + 18, 235, 21, w=500)
    # HP bar, shaped like the one in the series: tall on the left, stepped down on the right
    px, py = 40, 276
    b += (f'<path d="M{px} {py}h330v28h-170l-8 10h-152Z" fill="{INK}" opacity=".82"/>'
          f'<path d="M{px+44} {py+7}h278v8h-150l-6 6h-122Z" fill="#4c5170"/>'
          f'<clipPath id="b"><path d="M{px+44} {py+7}h278v8h-150l-6 6h-122Z"/></clipPath>'
          f'<g clip-path="url(#b)"><rect class="hp" x="{px+44}" y="{py+7}" width="278" height="14" fill="url(#hp)"/></g>')
    b += text("HP", px + 12, py + 21, 17, w=600)
    b += text("14500 / 14500", px + 322, py + 25.500, 11.5, w=600, anchor="end")
    b += "</g>"
    css = (".hp{transform-origin:84px 0;animation:hp 1.6s cubic-bezier(.2,.7,.2,1) .9s both}@keyframes hp{from{transform:scaleX(.12)}}"
           ".cut{stroke-dasharray:1;animation:cut 2.2s ease-out .3s both}@keyframes cut{0%{stroke-dashoffset:1;opacity:1}18%{stroke-dashoffset:0;opacity:1}100%{stroke-dashoffset:0;opacity:0}}"
           ".up{transform:translate(4px,-.5px);animation:up .5s ease-out .65s both}@keyframes up{from{transform:none}}"
           ".dn{transform:translate(-2px,.5px);animation:dn .5s ease-out .65s both}@keyframes dn{from{transform:none}}"
           ".castle{animation:fl 9s ease-in-out infinite alternate}@keyframes fl{to{transform:translateY(-6px)}}")
    save("hero", w, h, b, css, "Ryomotik, The Black Swordsman")

def status():
    b = window("Status") + text("Lv. 99", W - 18, 28, 19, ORANGE, 600, "end")
    for i, (k, v) in enumerate(STATUS):
        y = 74 + i * 33
        b += text(k, 22, y, 17, MUTE) + text(v, W - 18, y, 18, w=600, anchor="end")
        if i < len(STATUS) - 1:
            b += f'<path d="M22 {y+11.5}H{W-18}" stroke="{LINE}"/>'
    save("status", W, H, b, label="Player status")

def skills():
    for n, (name, rows) in enumerate(SKILLS):
        b = window("Sword skills" if n == 0 else "Support skills")
        for i, (skill, stack, val) in enumerate(rows):
            y = 70 + i * 55
            full = W - 40
            b += text(skill, 22, y, 18, w=600) + text(stack, W - 18, y, 16, MUTE, anchor="end")
            b += f'<rect x="22" y="{y+12}" width="{full}" height="7" fill="{INK}"/>'
            b += f'<rect x="22" y="{y+12}" width="{full*val/1000:.1f}" height="7" fill="{ORANGE if val == 1000 else WHITE}"/>'
        save(name, W, H, b, label="Skills", gap=5)

def relics():
    icon = {
        "sword": '<path d="M39 4l3 6-22 26-5-5Z" fill="#F4F5FA"/><path d="M39 4l3 6-22 26-2.500-2.500Z" fill="#AEB4CC"/><path d="M9 27l14 13M15 35l-9 10" stroke="#F2A33A" stroke-width="4" stroke-linecap="round"/>',
        "claw": '<path d="M12 6c-1 14 0 26 5 38 2-13 2-26-5-38ZM25 3c-1 15 0 29 4 43 3-15 3-29-4-43ZM38 6c-1 13 0 25 3 36 4-12 4-24-3-36Z" fill="#F4F5FA"/>',
    }
    for f, name, rarity, lines, ic in RELICS:
        h = 150
        b = window(name, h) + text(rarity, W - 18, 28, 16, ORANGE, anchor="end")
        b += f'<rect x="22" y="62" width="68" height="68" rx="3" fill="{INK}" stroke="{LINE}"/><g transform="translate(32 72)">{icon[ic]}</g>'
        for i, l in enumerate(lines):
            b += text(l, 108, 91 + i * 25, 18)
        save(f, W, h, b, label=name, gap=5)

def player():
    h = 150
    b = window("Now playing", h)
    for i, t in enumerate((.9, 1.3, .7, 1.1)):
        b += f'<rect class="q" style="animation-duration:{t}s;animation-delay:-{i*.37+.3:.2f}s" x="{W-46+i*7}" y="13" width="4" height="17" fill="{ORANGE}"/>'
    b += f'<circle cx="56" cy="96" r="34" fill="{INK}" stroke="{LINE}"/><path d="M47 80l25 16-25 16Z" fill="{WHITE}"/>'
    b += text("Swordland", 108, 88, 22, w=600) + text("Yuki Kajiura, Sword Art Online OST", 108, 113, 16.5, MUTE)
    b += f'<rect x="108" y="126" width="{W-126}" height="4" fill="{INK}"/><rect x="108" y="126" width="152" height="4" fill="{WHITE}"/>'
    save("player", W, h, b, ".q{transform-box:fill-box;transform-origin:50% 100%;animation:q 1s ease-in-out infinite alternate}@keyframes q{from{transform:scaleY(.25)}}", "Play Swordland on YouTube", gap=5)

def loot():
    h = 150
    b = window("Congratulations!", h) + text("Floor 100 cleared", W - 18, 28, 16, ORANGE, anchor="end")
    for i, (k, v) in enumerate((("Last attack bonus", "Coat of Midnight"), ("Experience", "14 500 000"), ("Col", "99 999 999"))):
        y = 70 + i * 32
        b += text(k, 22, y, 17, MUTE) + text(v, W - 18, y, 18, w=600, anchor="end")
        if i < 2:
            b += f'<path d="M22 {y+11}H{W-18}" stroke="{LINE}"/>'
    save("loot", W, h, b, label="Floor 100 cleared", gap=5)

for f in (hero, status, skills, relics, player, loot):
    f()
