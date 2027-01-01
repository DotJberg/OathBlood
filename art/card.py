"""Draws a unit's card as an SVG and turns it into a picture. Run: python3 art/card.py footmen

The numbers come from data/units.txt and the words from rules/units.blood, so a card can never disagree with the rules.
The portrait comes from `blender -b -P art/units.py -- footmen --only card`.
"""
import base64, math, pathlib, random, re, subprocess, sys
from xml.sax.saxutils import escape

ROOT = pathlib.Path(__file__).parent.parent
W, H = 750, 1050


def helps():
    """What each trait and skill does, as the rules say it."""
    text = (ROOT / "rules/units.blood").read_text(); words = lambda name: re.findall(r'"([^"]*)"', re.search(r"\b" + name + r": \[str; \d+\] = \[(.*?)\n\]", text, re.S)[1])
    names, says = words("TRAITS"), words("TRAIT_HELP"); assert len(names) == len(says), "TRAITS and TRAIT_HELP differ in length"
    return {**dict(zip(names, says)), **dict(re.findall(r'Skill \{ name: "([^"]+)", help: "([^"]*)"', text))}


def unit(name):
    lines = (ROOT / "data/units.txt").read_text().splitlines(); keys = next(l for l in lines if l.startswith("# id ")).split()[1:]
    for line in lines:
        if line.split()[:1] == [name]: return dict(zip(keys, line.split()))
    sys.exit(f"no unit called {name}")


def ridge(seed, y, rough, color, steps=60):
    """A line of far hills."""
    r = random.Random(seed); waves = [(r.uniform(0.004, 0.03), r.uniform(0, 6), r.uniform(0.3, 1)) for _ in range(5)]
    pts = [(x, y - rough * sum(a * math.sin(f * x + p) for f, p, a in waves)) for x in range(40, 711, 670 // steps)]
    return f'<path fill="{color}" d="M40 640 ' + " ".join(f"L{x} {q:.1f}" for x, q in pts) + ' L710 640 Z"/>'


def castle(x, y, s, color):
    out = ""
    for dx, w, h in ((-60, 26, 70), (-32, 64, 44), (34, 26, 86), (-10, 22, 112), (62, 40, 38)):
        out += f'<rect x="{x + dx * s}" y="{y - h * s}" width="{w * s}" height="{h * s + 30}" fill="{color}"/>'
        n = max(2, round(w / 10))
        for i in range(n): out += f'<rect x="{x + (dx + i * w / n) * s}" y="{y - (h + 6) * s}" width="{w / n * 0.55 * s}" height="{7 * s}" fill="{color}"/>'
        if h > 60: out += f'<path d="M{x + (dx - 3) * s} {y - (h + 5) * s} L{x + (dx + w / 2) * s} {y - (h + 38) * s} L{x + (dx + w + 3) * s} {y - (h + 5) * s} Z" fill="{color}"/>'
    return out


ICONS = {  # drawn in a 40 by 40 square
    "size": '<g fill="#7a5a34"><circle cx="9" cy="13" r="5"/><path d="M1 35 C1 23 4 20 9 20 C14 20 17 23 17 35 Z"/><circle cx="31" cy="13" r="5"/><path d="M23 35 C23 23 26 20 31 20 C36 20 39 23 39 35 Z"/></g><g fill="#3f5f94" stroke="#ddc896" stroke-width="2"><path d="M9 38 C9 23 13 19 20 19 C27 19 31 23 31 38 Z"/><circle cx="20" cy="10" r="7"/></g>',
    "armour": '<path d="M9 5 L15 3 C17 9 23 9 25 3 L31 5 L36 12 L31 17 L31 34 C24 38 16 38 9 34 L9 17 L4 12 Z" fill="#8f99a8" stroke="#4d5664" stroke-width="2"/><path d="M20 9 L20 36 M10 24 C15 27 25 27 30 24" stroke="#4d5664" stroke-width="2" fill="none"/>',
    "hp": '<path d="M20 36 C4 24 2 16 4 10 C7 3 16 3 20 11 C24 3 33 3 36 10 C38 16 36 24 20 36 Z" fill="#b9342c"/><path d="M9 11 C11 7 15 7 17 10" stroke="#f0a090" stroke-width="2.5" fill="none" stroke-linecap="round"/>',
    "power": '<g transform="rotate(45 20 20)"><path d="M17.5 27 L17.5 5 L20 0 L22.5 5 L22.5 27 Z" fill="#8f99a8"/><path d="M20 0 L22.5 5 L22.5 27 L20 27 Z" fill="#5f6876"/><rect x="11" y="27" width="18" height="4" rx="2" fill="#a87c2c"/><rect x="18" y="31" width="4" height="8" fill="#5a3a20"/><circle cx="20" cy="40" r="3" fill="#a87c2c"/></g>',
    "moves": '<path d="M12 3 L25 3 L25 21 C28 25 37 25 37 32 L37 34 L10 34 L10 28 C13 20 12 12 12 3 Z" fill="#6d4526"/><rect x="9" y="34" width="29" height="4" fill="#3a2414"/><path d="M12 9 L25 9" stroke="#c89a4a" stroke-width="3"/>',
    "range": '<circle cx="20" cy="20" r="16" fill="none" stroke="#5d6b3a" stroke-width="4"/><circle cx="20" cy="20" r="8" fill="none" stroke="#5d6b3a" stroke-width="3.5"/><circle cx="20" cy="20" r="3" fill="#b9342c"/>',
    "sight": '<path d="M2 20 C10 7 30 7 38 20 C30 33 10 33 2 20 Z" fill="#f4ecd4" stroke="#3a4a5c" stroke-width="3"/><circle cx="20" cy="20" r="8" fill="#4678a8"/><circle cx="20" cy="20" r="3.6" fill="#14181f"/><circle cx="17" cy="17" r="1.8" fill="#fff"/>',
}


def words(x, y, s, size, color="#2c2118", anchor="start", weight="500", extra=""):
    return f'<text x="{x}" y="{y}" font-family="IBM Plex Sans Condensed" font-weight="{weight}" font-size="{size}" fill="{color}" text-anchor="{anchor}" {extra}>{escape(s)}</text>'


def wrap(s, n):
    lines = [""]
    for w in s.split():
        if len(lines[-1]) + len(w) > n: lines.append("")
        lines[-1] += w + " "
    return [l.strip() for l in lines]


def card(name):
    u = unit(name); art = base64.b64encode((ROOT / f"data/art/cards/{name}.png").read_bytes()).decode()
    rnd = random.Random(name)
    title = name.replace("-", " ").upper()
    s = f'''<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" width="{W}" height="{H}" viewBox="0 0 {W} {H}">
<defs>
<linearGradient id="gold" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#f3d98b"/><stop offset=".3" stop-color="#b98a35"/><stop offset=".5" stop-color="#f7e6ab"/><stop offset=".72" stop-color="#8d6422"/><stop offset="1" stop-color="#e2bd62"/></linearGradient>
<linearGradient id="sky" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#33506f"/><stop offset=".45" stop-color="#a98f86"/><stop offset=".72" stop-color="#f0bd7a"/><stop offset="1" stop-color="#f7dca0"/></linearGradient>
<radialGradient id="sun" cx=".73" cy=".52" r=".45"><stop offset="0" stop-color="#fff3cf" stop-opacity=".95"/><stop offset="1" stop-color="#fff3cf" stop-opacity="0"/></radialGradient>
<linearGradient id="wood" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#2b3854"/><stop offset="1" stop-color="#141b2b"/></linearGradient>
<linearGradient id="page" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#eadcb8"/><stop offset="1" stop-color="#d3bd8c"/></linearGradient>
<linearGradient id="low" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#120d0a" stop-opacity="0"/><stop offset="1" stop-color="#120d0a" stop-opacity=".6"/></linearGradient>
<filter id="paper"><feTurbulence type="fractalNoise" baseFrequency=".035" numOctaves="5" seed="4"/><feColorMatrix values="0 0 0 0 .35  0 0 0 0 .22  0 0 0 0 .08  .55 0 0 0 -.18"/><feComposite in2="SourceGraphic" operator="in"/></filter>
<filter id="haze"><feGaussianBlur stdDeviation="1.6"/></filter><filter id="drop" x="-20%" y="-20%" width="140%" height="140%"><feGaussianBlur in="SourceAlpha" stdDeviation="5"/><feOffset dy="4" result="b"/><feMerge><feMergeNode in="b"/><feMergeNode in="SourceGraphic"/></feMerge></filter>
<clipPath id="window"><path d="M52 92 Q375 20 698 92 L698 640 L52 640 Z"/></clipPath><clipPath id="edge"><rect width="{W}" height="{H}" rx="34"/></clipPath>
</defs>
<g clip-path="url(#edge)">
<rect width="{W}" height="{H}" fill="url(#wood)"/>
<rect x="9" y="9" width="{W - 18}" height="{H - 18}" rx="28" fill="none" stroke="url(#gold)" stroke-width="10"/>
<rect x="23" y="23" width="{W - 46}" height="{H - 46}" rx="19" fill="none" stroke="#0a0e18" stroke-width="3"/>
<g clip-path="url(#window)"><rect x="40" y="20" width="670" height="640" fill="url(#sky)"/><rect x="40" y="20" width="670" height="640" fill="url(#sun)"/>'''
    for _ in range(16):
        x, y, w = rnd.uniform(40, 700), rnd.uniform(90, 330), rnd.uniform(70, 210)
        s += f'<ellipse cx="{x:.0f}" cy="{y:.0f}" rx="{w:.0f}" ry="{w * 0.075:.0f}" fill="#ffe9c8" opacity=".17" filter="url(#haze)"/>'
    s += ridge(3, 440, 20, "#a78f8d") + ridge(8, 475, 18, "#84757e") + f'<g filter="url(#haze)">{castle(160, 480, 1.15, "#6b6270")}</g>' + ridge(12, 520, 14, "#5d6055") + ridge(21, 575, 11, "#3c4830")
    s += f'''<image x="15" y="70" width="720" height="576" xlink:href="data:image/png;base64,{art}" filter="url(#drop)"/><rect x="40" y="500" width="670" height="145" fill="url(#low)"/></g>
<path d="M52 92 Q375 20 698 92 L698 640 L52 640 Z" fill="none" stroke="url(#gold)" stroke-width="8"/>
<path d="M36 640 L714 640 L714 1014 L36 1014 Z" fill="url(#page)"/><rect x="36" y="640" width="678" height="374" fill="#fff" filter="url(#paper)"/>
<path d="M36 640 L714 640 L714 1014 L36 1014 Z" fill="none" stroke="url(#gold)" stroke-width="5"/>
<g filter="url(#drop)"><path d="M22 604 L728 604 L708 644 L728 684 L22 684 L42 644 Z" fill="#1c2740" stroke="url(#gold)" stroke-width="6"/></g>'''
    s += words(375, 663, title, 52, "#f6e7ba", "middle", "500", 'letter-spacing="5"')
    # Cost seal
    seal = " ".join(f"{88 + (50 if i % 2 else 57) * math.cos(i * math.pi / 14):.1f},{92 + (50 if i % 2 else 57) * math.sin(i * math.pi / 14):.1f}" for i in range(28))
    s += f'<g filter="url(#drop)"><polygon points="{seal}" fill="url(#gold)"/><circle cx="88" cy="92" r="43" fill="#7c1f1b" stroke="#4c100e" stroke-width="3"/></g>' + words(88, 103, u["cost"], 40, "#fbeecb", "middle") + words(88, 122, "POINTS", 13, "#f0cfa0", "middle")
    s += words(375, 722, f'{u["faction"].replace("-", " ").title()}  ·  {u["class"].title()} {u["role"]}', 25, "#5b4427", "middle")
    near, far = u["range"].split("-"); blow = u["damage"].replace("x", " × ")
    row = (("size", "Squad", u["size"]), ("hp", "Health", u["health"]), ("armour", "Armour", u["armour"]), ("power", u["attack"].title(), blow), ("moves", "Moves", u["moves"]), ("range", "Range", "Melee" if far == "1" else f"{near}–{far}"), ("sight", "Sight", u["sight"]))
    for i, (k, label, value) in enumerate(row):
        x = 86 + i * 96.5
        s += f'<g transform="translate({x - 21} 746) scale(1.05)">{ICONS[k]}</g>' + words(x, 829, value, 31 if len(value) < 5 else 25, "#2c2118", "middle") + words(x, 852, label, 18, "#75603c", "middle")
    s += '<path d="M90 878 L660 878" stroke="#8d6a35" stroke-width="2"/><path d="M375 870 L385 878 L375 886 L365 878 Z" fill="#8d6a35"/>'
    y, told = 916, helps(); lines = [(t, told[t]) for t in u["abilities"].split(",") if t != "-"]
    if u["shield"] != "-": kind, much = u["shield"].split(":"); lines.insert(0, (kind, dict(block=f"stops {much}% of arrows", ward=f"soaks up {much} damage, and comes back after a turn without being hit", tide=f"soaks up {much} damage, and comes back beside water", shell=f"soaks up {much} damage")[kind]))
    for title_, text in lines:
        s += words(70, y, title_.title(), 25, "#7c1f1b")
        for line in wrap(text[0].upper() + text[1:] + ".", 44): s += words(222, y, line, 22, "#3b2c1c"); y += 26
        y += 5
    s += "</g></svg>"
    out = ROOT / f"build/art/card-{name}"
    out.with_suffix(".svg").write_text(s)
    subprocess.run(["inkscape", str(out.with_suffix(".svg")), "-o", str(out.with_suffix(".png"))], check=True, capture_output=True)


if __name__ == "__main__":
    for name in sys.argv[1:]: card(name)
