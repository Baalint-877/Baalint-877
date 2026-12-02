"""Builds the static animated SVGs used by the profile README.

Run:  python scripts/build_assets.py
Edit the constants below to tweak colours, texts and tech names.
"""
from __future__ import annotations

import random
from html import escape as esc
from pathlib import Path

OUT = Path(__file__).resolve().parent.parent / "assets"
OUT.mkdir(exist_ok=True)

BG = "#07060F"
VIOLET, CYAN, PINK = "#8B5CF6", "#22D3EE", "#F472B6"
TEXT, MUTED = "#EDEBFF", "#8A87A8"
SANS = "Inter, 'Segoe UI', system-ui, -apple-system, Helvetica, Arial, sans-serif"
MONO = "ui-monospace, SFMono-Regular, 'JetBrains Mono', Consolas, monospace"

NAME = "Baalintdev_exe"
ROLE = "DEVELOPER"
PILL = "based in Hungary"
TYPING = [
    "building things for the web",
    "learning something new every day",
    "turning ideas into working software",
]
# NOTE: placeholder content - replace with your real focus areas and tech.
FOCUS = [
    ("01", "Build", "Turning ideas into clean, working projects.", VIOLET),
    ("02", "Learn", "Exploring new languages, tools and concepts.", PINK),
    ("03", "Ship", "Getting things out the door and improving them.", CYAN),
]
ROW_1 = [("JavaScript", "#FDE047"), ("TypeScript", "#3B82F6"), ("Python", "#FACC15"),
         ("HTML", "#FB923C"), ("CSS", "#38BDF8"), ("Git", "#F87171")]
ROW_2 = [("React", "#22D3EE"), ("Node.js", "#4ADE80"), ("Tailwind", "#2DD4BF"),
         ("Vite", "#C084FC"), ("GitHub", "#E5E7EB"), ("VS Code", "#60A5FA")]


def write(name: str, body: str) -> None:
    (OUT / name).write_text(body, encoding="utf-8")
    print("wrote", name)


# ---------------------------------------------------------------- header
def header() -> str:
    w, h = 1000, 300
    fs = int(min(112, 820 / (len(NAME) * 0.6)))
    rnd = random.Random(7)
    particles = []
    for _ in range(26):
        x, y = rnd.randint(30, w - 30), rnd.randint(60, h - 20)
        r = rnd.choice([1, 1.4, 1.8, 2.2])
        dur = rnd.uniform(6, 13)
        delay = rnd.uniform(0, 8)
        col = rnd.choice([VIOLET, CYAN, PINK, "#FFFFFF"])
        particles.append(
            f'<circle cx="{x}" cy="{y}" r="{r}" fill="{col}" opacity="0">'
            f'<animate attributeName="cy" values="{y};{y-70}" dur="{dur:.1f}s" begin="{delay:.1f}s" repeatCount="indefinite"/>'
            f'<animate attributeName="opacity" values="0;0.9;0" dur="{dur:.1f}s" begin="{delay:.1f}s" repeatCount="indefinite"/></circle>'
        )
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" aria-label="{NAME} - {ROLE.title()}">
<defs>
<clipPath id="card"><rect width="{w}" height="{h}" rx="22"/></clipPath>
<filter id="blur" x="-50%" y="-50%" width="200%" height="200%"><feGaussianBlur stdDeviation="46"/></filter>
<filter id="glow" x="-20%" y="-40%" width="140%" height="180%"><feGaussianBlur stdDeviation="9" result="b"/><feMerge><feMergeNode in="b"/><feMergeNode in="SourceGraphic"/></feMerge></filter>
<linearGradient id="ink" x1="0" y1="0" x2="1" y2="0" gradientUnits="objectBoundingBox" spreadMethod="reflect">
<stop offset="0" stop-color="{CYAN}"/><stop offset=".5" stop-color="{VIOLET}"/><stop offset="1" stop-color="{PINK}"/>
<animateTransform attributeName="gradientTransform" type="translate" values="-1 0;1 0" dur="7s" repeatCount="indefinite"/>
</linearGradient>
<pattern id="grid" width="36" height="36" patternUnits="userSpaceOnUse"><path d="M36 0H0V36" fill="none" stroke="#fff" stroke-opacity=".05"/></pattern>
<radialGradient id="fade" cx=".5" cy=".5" r=".6"><stop offset="0" stop-color="#fff"/><stop offset="1" stop-color="#000"/></radialGradient>
<mask id="gridMask"><rect width="{w}" height="{h}" fill="url(#fade)"/></mask>
<linearGradient id="edge" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="{VIOLET}" stop-opacity=".7"/><stop offset=".5" stop-color="#fff" stop-opacity=".06"/><stop offset="1" stop-color="{CYAN}" stop-opacity=".7"/></linearGradient>
<style>
.in{{opacity:0;animation:rise 1.2s cubic-bezier(.2,.8,.2,1) forwards}}
.d1{{animation-delay:.15s}}.d2{{animation-delay:.45s}}.d3{{animation-delay:.75s}}
@keyframes rise{{from{{opacity:0;transform:translateY(18px)}}to{{opacity:1;transform:none}}}}
@keyframes pulse{{0%,100%{{opacity:1}}50%{{opacity:.25}}}}
.dot{{animation:pulse 1.8s ease-in-out infinite}}
</style>
</defs>
<g clip-path="url(#card)">
<rect width="{w}" height="{h}" fill="{BG}"/>
<g filter="url(#blur)">
<circle cx="190" cy="90" r="130" fill="{VIOLET}" opacity=".55"><animateTransform attributeName="transform" type="translate" values="0 0;120 50;30 -20;0 0" dur="16s" repeatCount="indefinite"/></circle>
<circle cx="520" cy="250" r="120" fill="{PINK}" opacity=".35"><animateTransform attributeName="transform" type="translate" values="0 0;-140 -50;90 -30;0 0" dur="19s" repeatCount="indefinite"/></circle>
<circle cx="830" cy="80" r="140" fill="{CYAN}" opacity=".40"><animateTransform attributeName="transform" type="translate" values="0 0;-110 60;40 90;0 0" dur="14s" repeatCount="indefinite"/></circle>
</g>
<rect width="{w}" height="{h}" fill="url(#grid)" mask="url(#gridMask)"/>
{"".join(particles)}
<g text-anchor="middle">
<g class="in d1"><text x="500" y="{150 + fs // 4}" font-family="{SANS}" font-size="{fs}" font-weight="800" letter-spacing="-2" fill="url(#ink)" filter="url(#glow)">{NAME}</text></g>
<g class="in d2"><text x="500" y="208" font-family="{SANS}" font-size="15" font-weight="600" letter-spacing="9" fill="{TEXT}" opacity=".85">{ROLE}</text></g>
<g class="in d3">
<rect x="402" y="232" width="196" height="34" rx="17" fill="#fff" fill-opacity=".06" stroke="#fff" stroke-opacity=".14"/>
<circle class="dot" cx="426" cy="249" r="4.5" fill="#4ADE80"/>
<text x="506" y="254" font-family="{MONO}" font-size="13" fill="{TEXT}">{esc(PILL)}</text>
</g>
</g>
</g>
<rect x=".5" y=".5" width="{w-1}" height="{h-1}" rx="22" fill="none" stroke="url(#edge)"/>
</svg>'''


# ---------------------------------------------------------------- typing
def typing() -> str:
    w, h = 1000, 56
    n = len(TYPING)
    parts = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" aria-label="{esc(" · ".join(TYPING))}">',
             '<defs>',
             f'<linearGradient id="t" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="{CYAN}"/><stop offset="1" stop-color="{PINK}"/></linearGradient>']
    cw = 11.0  # fixed advance per character
    dur = 5.0 * n
    body = []
    for i, line in enumerate(TYPING):
        tw = cw * len(line)
        x0 = (w - tw) / 2
        s = i / n
        a, b, c = s + 0.45 / n, s + 0.80 / n, s + 0.95 / n
        kt = f"0;{s:.4f};{a:.4f};{b:.4f};{c:.4f};1"
        vals = f"0;0;{tw:.1f};{tw:.1f};0;0"
        xs = f"{x0:.1f};{x0:.1f};{x0+tw:.1f};{x0+tw:.1f};{x0:.1f};{x0:.1f}"
        parts.append(f'<clipPath id="c{i}"><rect x="{x0:.1f}" y="0" width="0" height="{h}">'
                     f'<animate attributeName="width" values="{vals}" keyTimes="{kt}" dur="{dur}s" repeatCount="indefinite"/></rect></clipPath>')
        body.append(f'<text x="{x0:.1f}" y="34" font-family="{MONO}" font-size="18" textLength="{tw:.1f}" lengthAdjust="spacing" fill="url(#t)" clip-path="url(#c{i})">{esc(line)}</text>')
        body.append(f'<rect y="14" width="2" height="26" rx="1" fill="{TEXT}" opacity="0"><animate attributeName="x" values="{xs}" keyTimes="{kt}" dur="{dur}s" repeatCount="indefinite"/>'
                    f'<animate attributeName="opacity" values="0;0;1;1;0;0" keyTimes="{kt}" dur="{dur}s" repeatCount="indefinite"/></rect>')
    parts.append('</defs>')
    parts.extend(body)
    parts.append('</svg>')
    return "\n".join(parts)


# ---------------------------------------------------------------- focus cards
def focus() -> str:
    w, h = 1000, 170
    gap = 20
    cw = (w - gap * 2) / 3
    out = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" aria-label="Focus areas: native apps, game systems, web">',
           '<defs><style>',
           '@keyframes float{0%,100%{transform:translateY(0)}50%{transform:translateY(-5px)}}',
           '@keyframes shine{from{transform:translateX(-260px)}to{transform:translateX(420px)}}',
           '.f{animation:float 5s ease-in-out infinite}.s{animation:shine 4.5s ease-in-out infinite}',
           '</style>',
           '<linearGradient id="sh" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="#fff" stop-opacity="0"/><stop offset=".5" stop-color="#fff" stop-opacity=".09"/><stop offset="1" stop-color="#fff" stop-opacity="0"/></linearGradient>']
    for i, (_, _, _, col) in enumerate(FOCUS):
        x = i * (cw + gap)
        out.append(f'<clipPath id="k{i}"><rect x="{x}" y="6" width="{cw}" height="{h-12}" rx="18"/></clipPath>')
        out.append(f'<linearGradient id="g{i}" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="{col}"/><stop offset="1" stop-color="{col}" stop-opacity="0"/></linearGradient>')
    out.append('</defs>')
    for i, (num, title, desc, col) in enumerate(FOCUS):
        x = i * (cw + gap)
        out.append(f'<g class="f" style="animation-delay:{i*0.7}s">')
        out.append(f'<rect x="{x}" y="6" width="{cw}" height="{h-12}" rx="18" fill="#fff" fill-opacity=".04" stroke="#fff" stroke-opacity=".10"/>')
        out.append(f'<g clip-path="url(#k{i})"><rect x="{x}" y="6" width="{cw}" height="3" fill="url(#g{i})"/>'
                   f'<rect class="s" style="animation-delay:{i*0.9}s" x="{x}" y="6" width="120" height="{h-12}" fill="url(#sh)" transform="skewX(-18)"/></g>')
        out.append(f'<circle cx="{x+cw-44}" cy="52" r="26" fill="{col}" fill-opacity=".12"/>'
                   f'<circle cx="{x+cw-44}" cy="52" r="5" fill="{col}"><animate attributeName="r" values="4;8;4" dur="3s" repeatCount="indefinite"/></circle>')
        out.append(f'<text x="{x+26}" y="52" font-family="{MONO}" font-size="13" fill="{col}">{num}</text>')
        out.append(f'<text x="{x+26}" y="86" font-family="{SANS}" font-size="22" font-weight="700" fill="{TEXT}">{title}</text>')
        # wrap desc roughly
        words, lines, cur = desc.split(), [], ""
        for wd in words:
            if len(cur) + len(wd) > 34:
                lines.append(cur); cur = wd
            else:
                cur = (cur + " " + wd).strip()
        lines.append(cur)
        for j, ln in enumerate(lines[:2]):
            out.append(f'<text x="{x+26}" y="{114+j*20}" font-family="{SANS}" font-size="13.5" fill="{MUTED}">{ln}</text>')
        out.append('</g>')
    out.append('</svg>')
    return "\n".join(out)


# ---------------------------------------------------------------- stack marquee
def stack() -> str:
    w, h = 1000, 150
    chip_h, gapx = 40, 14

    def chip_w(t: str) -> float:
        return 46 + len(t) * 9.2

    def row(items, y, speed, reverse):
        total = sum(chip_w(t) + gapx for t, _ in items)
        reps = 3
        g = []
        x = 0.0
        for _ in range(reps):
            for t, col in items:
                cwid = chip_w(t)
                g.append(f'<g transform="translate({x:.1f} {y})"><rect width="{cwid:.1f}" height="{chip_h}" rx="20" fill="#fff" fill-opacity=".05" stroke="#fff" stroke-opacity=".12"/>'
                         f'<circle cx="22" cy="20" r="5" fill="{col}"/><circle cx="22" cy="20" r="5" fill="{col}" opacity=".5"><animate attributeName="r" values="5;11;5" dur="3.2s" repeatCount="indefinite"/><animate attributeName="opacity" values=".5;0;.5" dur="3.2s" repeatCount="indefinite"/></circle>'
                         f'<text x="38" y="25" font-family="{SANS}" font-size="14.5" font-weight="600" fill="{TEXT}">{t}</text></g>')
                x += cwid + gapx
        frm, to = (-total, 0) if reverse else (0, -total)
        dur = total / speed
        return (f'<g><animateTransform attributeName="transform" type="translate" from="{frm:.1f} 0" to="{to:.1f} 0" dur="{dur:.1f}s" repeatCount="indefinite"/>'
                + "".join(g) + '</g>')

    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" aria-label="Tech stack: {", ".join(t for t,_ in ROW_1+ROW_2)}">
<defs>
<linearGradient id="m" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="#000"/><stop offset=".08" stop-color="#fff"/><stop offset=".92" stop-color="#fff"/><stop offset="1" stop-color="#000"/></linearGradient>
<mask id="mm"><rect width="{w}" height="{h}" fill="url(#m)"/></mask>
</defs>
<g mask="url(#mm)">
{row(ROW_1, 20, 38, False)}
{row(ROW_2, 80, 30, True)}
</g>
</svg>'''


# ---------------------------------------------------------------- footer
def footer() -> str:
    w, h = 1000, 120
    def wave(y, amp, col, op, dur, shift):
        path = f"M0 {y}"
        for k in range(0, 5):
            path += f" q125 {-amp} 250 0 t250 0" if k == 0 else ""
        # seamless wave: width 2000, translate by one 1000 period
        d = f"M0 {y} " + " ".join(f"q125 {-amp if i%2==0 else amp} 250 0".replace("q125 ", "q125 ") for i in range(8)) + f" V{h} H0 Z"
        # use smooth 't' for continuous curve
        d = f"M0 {y} q125 {-amp} 250 0 " + "t250 0 " * 7 + f"V{h} H0Z"
        return (f'<path d="{d}" fill="{col}" fill-opacity="{op}">'
                f'<animateTransform attributeName="transform" type="translate" from="{-1000 if shift else 0} 0" to="{0 if shift else -1000} 0" dur="{dur}s" repeatCount="indefinite"/></path>')
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" aria-label="">
<defs>
<linearGradient id="fw" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="{CYAN}"/><stop offset=".5" stop-color="{VIOLET}"/><stop offset="1" stop-color="{PINK}"/></linearGradient>
</defs>
<g>
{wave(70, 22, "url(#fw)", .18, 16, True)}
{wave(82, 18, "url(#fw)", .30, 11, False)}
{wave(96, 14, "url(#fw)", .55, 8, True)}
</g>
</svg>'''


if __name__ == "__main__":
    write("header.svg", header())
    write("typing.svg", typing())
    write("focus.svg", focus())
    write("stack.svg", stack())
    write("footer.svg", footer())
