#!/usr/bin/env python3
"""
Vormela Core — GitHub profile asset builder.

Generates every animated SVG used by profile/README.md, in a dark and a light
variant, from the official brand masters in /source:

  source/logo/   official logo masters (copied verbatim from the brand kit)
  source/fonts/  Manrope WOFF2 (OFL) — embedded so SVGs render in Manrope on GitHub
  source/icons/  official 24x24 corporate icons (recoloured per theme only)

Rules this script follows (from the Vormela Core master brand context):
  * Logo artwork is never redrawn. Master SVG geometry is embedded as-is.
    The only motion applied to the mark is a temporary translate of each
    original blade that resolves into the exact approved geometry.
  * Palette is the locked six colours (opacity is used for hierarchy only).
  * Manrope only. Expanding Architecture graphic language (Nested Frames,
    Expanding Planes, Architectural Crops). No glow, no gradients, no neon.
  * Every animation plays once and holds. The *final* frame is the CSS base
    state, so prefers-reduced-motion shows the finished composition.

Usage:  python3 scripts/build_assets.py
Output: profile/assets/*.svg
"""
from __future__ import annotations

import base64
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SRC = ROOT / "source"
OUT = ROOT / "profile" / "assets"

# ── Palette: Malachite (website v2, brand/tokens/direction-b.css) ─────────────
# Variable names are kept from the original bronze build so the layout code is
# unchanged; the values are the live website palette since 14 Nov 2026.
OBSIDIAN = "#07110D"   # Night: dark canvas
IVORY = "#F5F5EF"      # Bone: light canvas
BRONZE = "#34C489"     # Jade (bright): accent on dark
GREEN = "#0F6B45"      # Jade (text): accent text on light, AA
GRAPHITE = "#14241D"   # Raised dark surface
STONE = "#7A827E"      # Neutral 500
DEEP = "#0E3B2E"       # Deep green: brand secondary
JADE = "#1E9E6A"       # Jade: brand primary
LIME = "#C6F04E"       # Lime: signal, used sparingly

THEMES = {
    "dark": dict(
        bg=OBSIDIAN, fg=IVORY, line=BRONZE,
        # jade on night passes AA for text
        accent=BRONZE,
        tonal=GRAPHITE, tonal_op=1.0,
        logo_primary="vormela-core_primary_full-colour-for-dark-bg.svg",
        logo_horizontal="vormela-core_horizontal_full-colour-for-dark-bg.svg",
    ),
    "light": dict(
        bg=IVORY, fg=OBSIDIAN, line=BRONZE,
        # bright jade on bone is decorative only → jade-text for text
        accent=GREEN,
        tonal=OBSIDIAN, tonal_op=0.07,
        logo_primary="vormela-core_primary_full-colour-for-light-bg.svg",
        logo_horizontal="vormela-core_horizontal_full-colour-for-light-bg.svg",
    ),
}

EASE = "cubic-bezier(.16,1,.3,1)"  # controlled expo-out: cinematic, never bouncy


# ── Helpers ──────────────────────────────────────────────────────────────────
def font_faces(weights: tuple[int, ...]) -> str:
    rules = []
    for w in weights:
        data = (SRC / "fonts" / f"manrope-latin-{w}-normal.woff2").read_bytes()
        b64 = base64.b64encode(data).decode()
        rules.append(
            "@font-face{font-family:'Manrope';font-style:normal;"
            f"font-weight:{w};src:url(data:font/woff2;base64,{b64}) format('woff2')}}"
        )
    return "".join(rules)


def master(name: str) -> tuple[str, str]:
    """Return (viewBox, inner markup) of an official logo master, untouched."""
    raw = (SRC / "logo" / name).read_text()
    vb = re.search(r'viewBox="([^"]+)"', raw).group(1)
    inner = re.sub(r"^.*?<svg[^>]*>", "", raw, flags=re.S)
    inner = re.sub(r"</svg>\s*$", "", inner, flags=re.S)
    return vb, inner


def logo(name: str, x: float, y: float, w: float, cls: str = "", style: str = "") -> str:
    vb = master(name)[0]
    _, _, vw, vh = map(float, vb.split())
    h = w * vh / vw
    return (
        f'<svg x="{x:.2f}" y="{y:.2f}" width="{w:.2f}" height="{h:.2f}" viewBox="{vb}" '
        f'class="{cls}" style="{style}" overflow="visible">{master(name)[1]}</svg>'
    )


def assembling_mark(x: float, y: float, w: float, delay: float = 1.0) -> str:
    """The official bronze mark; each original blade slides in and resolves exactly."""
    vb, inner = master("vormela-core_mark_bronze.svg")
    polys = re.findall(r"<polygon[^>]+/>", inner)
    _, _, vw, vh = map(float, vb.split())
    h = w * vh / vw
    blades = "".join(
        f'<g class="blade b{i}" style="animation-delay:{delay + i * 0.14:.2f}s">{p}</g>'
        for i, p in enumerate(polys)
    )
    return f'<svg x="{x:.2f}" y="{y:.2f}" width="{w:.2f}" height="{h:.2f}" viewBox="{vb}" overflow="visible">{blades}</svg>'


def rect_path(x: float, y: float, w: float, h: float) -> str:
    # <path> (not <rect>) so pathLength-based drawing works in every engine
    return f"M{x:.2f} {y:.2f}H{x + w:.2f}V{y + h:.2f}H{x:.2f}Z"


def esc(s: str) -> str:
    return s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")


BASE_CSS = f"""
.t{{font-family:'Manrope',system-ui,sans-serif}}
.cap{{text-transform:uppercase;letter-spacing:.09em;font-weight:500}}
.draw{{stroke-dasharray:1;stroke-dashoffset:0;animation:draw 1.4s {EASE} both}}
.rise{{animation:rise 1.1s {EASE} both}}
.fade{{animation:fade .9s ease-out both}}
.grow-x{{transform-box:fill-box;transform-origin:left center;animation:growx 1.2s {EASE} both}}
.pop{{transform-box:fill-box;transform-origin:center;animation:pop 1.2s {EASE} both}}
.converge{{transform-box:fill-box;transform-origin:center;animation:converge 1.6s {EASE} both}}
@keyframes draw{{from{{stroke-dashoffset:1}}to{{stroke-dashoffset:0}}}}
@keyframes rise{{from{{transform:translateY(140px)}}to{{transform:none}}}}
@keyframes fade{{from{{opacity:0}}to{{opacity:1}}}}
@keyframes growx{{from{{transform:scaleX(0)}}to{{transform:none}}}}
@keyframes pop{{from{{transform:scale(.55);opacity:0}}to{{transform:none;opacity:1}}}}
@keyframes converge{{from{{transform:scale(1.45);opacity:0}}to{{transform:none;opacity:1}}}}
@media (prefers-reduced-motion:reduce){{*{{animation:none!important}}}}
"""


def doc(w: int, h: int, title: str, desc: str, css: str, body: str, weights=(400, 500, 600, 700, 800)) -> str:
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" '
        f'role="img" aria-labelledby="t d">'
        f'<title id="t">{esc(title)}</title><desc id="d">{esc(desc)}</desc>'
        f"<style>{font_faces(weights)}{BASE_CSS}{css}</style>{body}</svg>\n"
    )


def meta_row(T: dict, y: float, items: list[tuple[float, str, str]], rule_y: float, delay=0.0) -> str:
    """CRL / Signal-A style index row: small caps labels spread across the grid."""
    out = []
    for i, (x, text, anchor) in enumerate(items):
        out.append(
            f'<text class="t cap fade" x="{x}" y="{y}" font-size="17" fill="{T["fg"]}" '
            f'fill-opacity=".72" text-anchor="{anchor}" style="animation-delay:{delay + i * .08:.2f}s">{esc(text)}</text>'
        )
    out.append(
        f'<path class="draw" pathLength="1" d="M72 {rule_y}H1208" stroke="{T["fg"]}" '
        f'stroke-opacity=".22" stroke-width="1" style="animation-delay:{delay:.2f}s"/>'
    )
    return "".join(out)


# ── 1. Hero ──────────────────────────────────────────────────────────────────
def hero(T: dict, theme: str) -> str:
    W, H = 1280, 720
    cx, cy = 960, 352
    frames = []
    w0 = 224
    for k in range(10):
        fw = w0 * 1.25 ** k
        fh = fw * 9 / 16
        op = 0.85 - k * 0.11 if k < 5 else max(0.07, 0.3 - (k - 4) * 0.05)
        frames.append(
            f'<path class="draw" pathLength="1" d="{rect_path(cx - fw / 2, cy - fh / 2, fw, fh)}" '
            f'fill="none" stroke="{T["line"]}" stroke-width="1.5" stroke-opacity="{op:.2f}" '
            f'style="animation-delay:{0.25 + k * 0.11:.2f}s;animation-duration:{1.3 + k * .12:.2f}s"/>'
        )
    mark_w = 150
    mark_h = mark_w * 589.58 / 1000
    mark = assembling_mark(cx - mark_w / 2, cy - mark_h / 2, mark_w, delay=1.0)

    # odometer 000 → 100 (step 4), base state = final value
    step = 30
    nums = "".join(
        f'<text x="968" y="{664 + i * step}" class="t cap" font-size="17" fill="{T["accent"]}">{i * 4:03d}%</text>'
        for i in range(26)
    )
    counter = (
        f'<clipPath id="odo"><rect x="960" y="645" width="90" height="26"/></clipPath>'
        f'<g clip-path="url(#odo)"><g class="odo">{nums}</g></g>'
    )
    css = f"""
.blade{{animation:blade 1.15s {EASE} both}}
.b0{{--x:-420px;--y:-260px}} .b1{{--x:460px;--y:-220px}} .b2{{--x:120px;--y:420px}}
@keyframes blade{{from{{transform:translate(var(--x),var(--y));opacity:0}}to{{transform:none;opacity:1}}}}
.odo{{transform:translateY(-{25 * step}px);animation:odo 3s steps(25,end) .25s both}}
@keyframes odo{{from{{transform:translateY(0)}}to{{transform:translateY(-{25 * step}px)}}}}
.prog{{transform-box:fill-box;transform-origin:left center;animation:growx 3s cubic-bezier(.65,0,.35,1) .25s both}}
.waitA{{opacity:0;animation:waitA 4.1s linear both}}
.waitB{{animation:waitB 4.4s linear both}}
@keyframes waitA{{0%,88%{{opacity:1}}100%{{opacity:0}}}}
@keyframes waitB{{0%,90%{{opacity:0}}100%{{opacity:1}}}}
"""
    fg = T["fg"]
    body = f"""
<rect width="{W}" height="{H}" fill="{T['bg']}"/>
<clipPath id="cv"><rect width="{W}" height="{H}"/></clipPath>
<g clip-path="url(#cv)">{''.join(frames)}</g>
{mark}
{meta_row(T, 56, [(72, '(001)', 'start'), (232, 'Vormela Core', 'start'), (520, 'Organisation profile', 'start'), (840, 'Index / GitHub', 'start'), (1208, '(2026)', 'end')], 82)}
<text class="t fade" x="72" y="336" font-size="22" font-weight="500" fill="{fg}" fill-opacity=".72" style="animation-delay:1.5s">(ERP &amp; Frappe · SaaS products · Custom software &amp; AI)</text>
<clipPath id="l1"><rect x="0" y="360" width="900" height="114"/></clipPath>
<clipPath id="l2"><rect x="0" y="478" width="900" height="118"/></clipPath>
<g clip-path="url(#l1)"><g class="rise" style="animation-delay:1.65s">
<text class="t" x="66" y="452" font-size="112" font-weight="700" letter-spacing="-3" fill="{fg}">Make <tspan fill="{T['accent']}" font-weight="800">More</tspan></text></g></g>
<g clip-path="url(#l2)"><g class="rise" style="animation-delay:1.8s">
<text class="t" x="66" y="570" font-size="112" font-weight="700" letter-spacing="-3" fill="{fg}">Possible.</text></g></g>
<path d="M72 624H1208" stroke="{fg}" stroke-opacity=".16"/>
<rect class="prog" x="72" y="623" width="1136" height="2" fill="{T['line']}"/>
<text class="t cap" x="72" y="664" font-size="17" fill="{fg}">Possibility</text>
<g class="waitA">
<text class="t cap" x="352" y="664" font-size="17" fill="{fg}" fill-opacity=".72">is expanding…</text>
<text class="t cap" x="640" y="664" font-size="17" fill="{fg}" fill-opacity=".72">Please</text>
<text class="t cap" x="760" y="664" font-size="17" fill="{fg}" fill-opacity=".72">hold</text></g>
<g class="waitB">
<text class="t cap" x="352" y="664" font-size="17" fill="{fg}" fill-opacity=".72">takes shape</text>
<text class="t cap" x="640" y="664" font-size="17" fill="{fg}" fill-opacity=".72">vormelacore.com</text></g>
{counter}
<text class="t cap" x="1060" y="664" font-size="17" fill="{fg}" fill-opacity=".72">out of</text>
<text class="t cap" x="1208" y="664" font-size="17" fill="{fg}" text-anchor="end">100%</text>
"""
    return doc(
        W, H, "Vormela Core — Make More Possible.",
        "Vormela Core's three-blade mark sits inside nested architectural frames that expand outward. "
        "Headline: Make More Possible. Subline: ERP and Frappe, SaaS products, custom software and AI.",
        css, body, weights=(500, 700, 800),
    )


# ── 2. Section headers ───────────────────────────────────────────────────────
SECTIONS = [
    ("01", "Position", "What we are building,", "and what we will not become."),
    ("02", "Principles", "Seven rules we design by,", "in product, code and brand."),
    ("03", "Pillars", "Three pillars.", "One core."),
    ("04", "System", "The visual language,", "documented in the open."),
    ("05", "Signal", "Where to find us,", "and how to follow along."),
]


def section(T: dict, n: str, name: str, d1: str, d2: str) -> str:
    W, H = 1280, 236
    fg = T["fg"]
    # small nested-frame glyph that expands (signature motion, miniature)
    glyph = "".join(
        f'<path class="pop" d="{rect_path(1208 - 64 * s, 96, 64 * s, 36 * s)}" '
        f'fill="none" stroke="{T["line"]}" stroke-width="1.25" stroke-opacity="{0.35 + s * .4:.2f}" '
        f'style="animation-delay:{0.5 + (1 - s) * 1.2:.2f}s"/>'
        for s in (1.0, 0.75, 0.5)
    )
    body = f"""
<rect width="{W}" height="{H}" fill="{T['bg']}"/>
{meta_row(T, 44, [(72, f'({n})', 'start'), (232, name, 'start'), (640, 'Vormela Core / Profile', 'start'), (1208, f'({n} / 05)', 'end')], 68)}
{glyph}
<clipPath id="c"><rect x="0" y="90" width="1000" height="124"/></clipPath>
<g clip-path="url(#c)"><g class="rise" style="animation-delay:.25s">
<text class="t" x="64" y="194" font-size="104" font-weight="700" letter-spacing="-2.5" fill="{fg}"><tspan fill="{T['accent']}" font-weight="500">/</tspan>{esc(name)}</text></g></g>
<text class="t fade" x="1208" y="168" font-size="20" font-weight="500" fill="{fg}" fill-opacity=".72" text-anchor="end" style="animation-delay:.7s">{esc(d1)}</text>
<text class="t fade" x="1208" y="196" font-size="20" font-weight="500" fill="{fg}" fill-opacity=".72" text-anchor="end" style="animation-delay:.82s">{esc(d2)}</text>
"""
    return doc(W, H, f"{n} — {name}", f"Section {n}: {name}. {d1} {d2}", "", body, weights=(500, 700))


# ── 3. Architectural crop band: Make / MORE / Possible. ─────────────────────
def crop_band(T: dict) -> str:
    W, H = 1280, 380
    fg = T["fg"]
    word = (
        '<text class="t" x="640" y="{y}" font-size="440" font-weight="800" letter-spacing="-18" '
        'text-anchor="middle" fill="{c}" fill-opacity="{o}">MORE</text>'
    )
    base = word.format(y=352, c=T["tonal"], o=T["tonal_op"])
    lens_word = word.format(y=352, c=BRONZE, o=1)
    css = f"""
.lens{{animation:lens 2.6s {EASE} .5s both}}
@keyframes lens{{from{{transform:translateX(-560px)}}to{{transform:none}}}}
.planeL{{transform-box:fill-box;transform-origin:left center;animation:shut 1.3s {EASE} both}}
.planeR{{transform-box:fill-box;transform-origin:right center;animation:shut 1.3s {EASE} both}}
@keyframes shut{{from{{transform:none}}to{{transform:scaleX(0)}}}}
.planeL,.planeR{{transform:scaleX(0)}}
"""
    lx, ly, lw, lh = 700, 92, 300, 210
    body = f"""
<rect width="{W}" height="{H}" fill="{T['bg']}"/>
<clipPath id="band"><rect x="72" y="70" width="1136" height="254"/></clipPath>
<g clip-path="url(#band)">{base}
<clipPath id="lensclip"><rect class="lens" x="{lx}" y="{ly}" width="{lw}" height="{lh}"/></clipPath>
<g clip-path="url(#lensclip)">{lens_word}</g>
<rect class="planeL" x="72" y="70" width="568" height="254" fill="{GRAPHITE}"/>
<rect class="planeR" x="640" y="70" width="568" height="254" fill="{GRAPHITE}"/>
</g>
<path class="draw" pathLength="1" d="{rect_path(72, 70, 1136, 254)}" fill="none" stroke="{fg}" stroke-opacity=".18"/>
<g class="lens"><rect x="{lx}" y="{ly}" width="{lw}" height="{lh}" fill="none" stroke="{T['line']}" stroke-width="1.5"/>
<text class="t cap" x="{lx}" y="{ly - 10}" font-size="15" fill="{T['accent']}">Fig. 01 — Architectural crop</text></g>
<text class="t fade" x="72" y="44" font-size="26" font-weight="700" fill="{fg}" style="animation-delay:.9s">Make</text>
<text class="t cap fade" x="1208" y="42" font-size="17" fill="{fg}" fill-opacity=".72" text-anchor="end" style="animation-delay:1s">Expanding possibilities</text>
<text class="t cap fade" x="72" y="360" font-size="17" fill="{fg}" fill-opacity=".72" style="animation-delay:1.1s">Three pillars · One core</text>
<text class="t fade" x="1208" y="362" font-size="26" font-weight="700" fill="{fg}" text-anchor="end" style="animation-delay:1.2s">Possible.</text>
"""
    return doc(
        W, H, "Make More Possible.",
        "The word MORE set very large and cropped by an architectural frame, read with 'Make' above and "
        "'Possible.' below. A jade crop window slides across the word.",
        css, body, weights=(500, 700, 800),
    )


def theme_is_dark(T: dict) -> bool:
    return T["bg"] == OBSIDIAN


# ── 4. Principles ledger (GRIDS / Signal-A style index) ──────────────────────
PRINCIPLES = [
    ("Clarity before decoration", "Clarity"),
    ("Purpose before novelty", "Purpose"),
    ("Useful innovation over technology theatre", "Utility"),
    ("Confidence without arrogance", "Character"),
    ("Premium through restraint, consistency and craft", "Craft"),
    ("A connected ecosystem with clear product identities", "Ecosystem"),
    ("Long-term credibility over short-term hype", "Longevity"),
]


def ledger(T: dict) -> str:
    W = 1280
    top, rh = 96, 80
    H = top + rh * len(PRINCIPLES) + 32
    fg = T["fg"]
    rows = []
    for i, (title, key) in enumerate(PRINCIPLES):
        y0 = top + i * rh
        d = 0.35 + i * 0.12
        rows.append(f"""
<clipPath id="r{i}"><rect x="0" y="{y0 + 6}" width="{W}" height="{rh - 8}"/></clipPath>
<g clip-path="url(#r{i})"><g class="rise" style="animation-delay:{d:.2f}s;animation-duration:1s">
<text class="t" x="72" y="{y0 + 50}" font-size="19" font-weight="600" fill="{T['accent']}">{i + 1:02d}</text>
<text class="t" x="200" y="{y0 + 52}" font-size="30" font-weight="600" letter-spacing="-.4" fill="{fg}">{esc(title)}</text>
<text class="t cap" x="1208" y="{y0 + 50}" font-size="16" fill="{fg}" fill-opacity=".62" text-anchor="end">/ {esc(key)}</text>
</g></g>
<path class="draw" pathLength="1" d="M72 {y0 + rh}H1208" stroke="{fg}" stroke-opacity=".18" style="animation-delay:{d - .1:.2f}s"/>""")
    body = f"""
<rect width="{W}" height="{H}" fill="{T['bg']}"/>
{meta_row(T, 50, [(72, '(Index)', 'start'), (200, 'Experience principle', 'start'), (1208, 'Keyword', 'end')], 74)}
{''.join(rows)}
"""
    alt = "Seven experience principles: " + "; ".join(f"{i + 1:02d} {t}" for i, (t, _) in enumerate(PRINCIPLES)) + "."
    return doc(W, H, "Experience principles", alt, "", body, weights=(500, 600))


# ── 5. Palette as Expanding Planes ───────────────────────────────────────────
PALETTE = [
    ("Night", OBSIDIAN, "Dark canvas", 0.31, IVORY),
    ("Bone", IVORY, "Light canvas", 0.24, OBSIDIAN),
    ("Deep green", DEEP, "Brand secondary", 0.16, IVORY),
    ("Jade", JADE, "Brand primary", 0.12, OBSIDIAN),
    ("Jade bright", BRONZE, "Accent on dark", 0.095, OBSIDIAN),
    ("Lime", LIME, "Signal, sparingly", 0.075, OBSIDIAN),
]


def palette(T: dict) -> str:
    W, H = 1280, 470
    fg = T["fg"]
    x = 72.0
    gap = 8
    total = 1136 - gap * (len(PALETTE) - 1)
    planes = []
    for i, (name, hexv, role, frac, ink) in enumerate(PALETTE):
        w = total * frac
        d = 0.3 + i * 0.12
        border = ""
        if hexv == T["bg"]:
            border = f' stroke="{fg}" stroke-opacity=".28"'
        tx = x + 40
        planes.append(f"""
<rect class="grow-x" x="{x:.1f}" y="100" width="{w:.1f}" height="320" fill="{hexv}"{border} style="animation-delay:{d:.2f}s"/>
<g class="fade" style="animation-delay:{d + .55:.2f}s">
<text class="t" x="{x + 18:.1f}" y="128" font-size="15" font-weight="600" fill="{ink}" fill-opacity=".8">{i + 1:02d}</text>
<g transform="translate({tx:.1f} 400) rotate(-90)">
<text class="t" x="0" y="0" font-size="22" font-weight="700" fill="{ink}">{name}</text>
<text class="t" x="0" y="26" font-size="16" font-weight="500" fill="{ink}" fill-opacity=".85">{hexv} — {role}</text></g></g>""")
        x += w + gap
    body = f"""
<rect width="{W}" height="{H}" fill="{T['bg']}"/>
{meta_row(T, 50, [(72, '(Palette)', 'start'), (232, 'Hierarchy, not equality', 'start'), (1208, 'Malachite · light + dark', 'end')], 74)}
{''.join(planes)}
<text class="t cap fade" x="72" y="452" font-size="15" fill="{fg}" fill-opacity=".62" style="animation-delay:1.4s">Plane width = share of use. Night and bone lead · lime stays scarce.</text>
"""
    alt = "Colour palette shown as planes sized by usage: " + "; ".join(f"{n} {h} ({r})" for n, h, r, _, _ in PALETTE) + "."
    return doc(W, H, "Vormela Core palette", alt, "", body, weights=(500, 600, 700))


# ── 6. Ecosystem architecture ────────────────────────────────────────────────
def ecosystem(T: dict) -> str:
    W, H = 1280, 660
    fg = T["fg"]
    slots = []
    sw, sh, sy = 344, 262, 214
    pillars = [
        ("pillar / 01", "ERP &amp; Frappe", "ERPNext, custom Frappe apps"),
        ("pillar / 02", "SaaS", "Vormela Orbit CRM, in development"),
        ("pillar / 03", "Software", "Custom software &amp; AI automation"),
    ]
    for i in range(3):
        sx = 100 + i * (sw + 24)
        d = 1.0 + i * 0.22
        inner = "".join(
            f'<path class="pop" d="{rect_path(sx + k * 14, sy + k * 14, sw - k * 28, sh - k * 28)}" fill="none" '
            f'stroke="{T["line"] if k == 0 else fg}" stroke-width="{1.5 if k == 0 else 1}" '
            f'stroke-opacity="{0.9 if k == 0 else 0.22 - k * 0.06:.2f}" style="animation-delay:{d + k * .12:.2f}s"/>'
            for k in range(3)
        )
        slots.append(f"""{inner}
<g class="fade" style="animation-delay:{d + .45:.2f}s">
<text class="t" x="{sx + 44}" y="{sy + 66}" font-size="17" font-weight="600" letter-spacing=".6" fill="{T['accent']}">{pillars[i][0]}</text>
<text class="t" x="{sx + 42}" y="{sy + 150}" font-size="44" font-weight="700" letter-spacing="-1" fill="{fg}">{pillars[i][1]}<tspan class="caret" fill="{T['line']}">_</tspan></text>
<text class="t" x="{sx + 44}" y="{sy + 214}" font-size="18" font-weight="500" fill="{fg}" fill-opacity=".72">{pillars[i][2]}</text></g>""")
    css = """
.caret{animation:blink 1s steps(1,end) 1.8s 5 both}
@keyframes blink{0%{opacity:1}50%{opacity:0}}
"""
    body = f"""
<rect width="{W}" height="{H}" fill="{T['bg']}"/>
{meta_row(T, 50, [(72, '(Architecture)', 'start'), (272, 'Three pillars, one core', 'start'), (1208, '(Status: building)', 'end')], 74)}
<path class="draw" pathLength="1" d="{rect_path(72, 100, 1136, 494)}" fill="none" stroke="{fg}" stroke-opacity=".35" stroke-width="1.25" style="animation-delay:.2s;animation-duration:1.8s"/>
<g class="fade" style="animation-delay:.6s">
<text class="t" x="100" y="146" font-size="26" font-weight="700" fill="{fg}">Vormela Core</text>
<text class="t" x="100" y="176" font-size="18" font-weight="500" fill="{fg}" fill-opacity=".72">Technology company · UK, Europe, the Gulf and the US</text></g>
{logo('vormela-core_mark_bronze.svg', 1110, 124, 70, 'fade', 'animation-delay:.8s')}
{''.join(slots)}
<g class="fade" style="animation-delay:1.9s">
<path d="M100 518H1180" stroke="{fg}" stroke-opacity=".2"/>
<text class="t" x="100" y="560" font-size="20" font-weight="600" fill="{fg}">Labs</text>
<text class="t" x="232" y="560" font-size="18" font-weight="500" fill="{fg}" fill-opacity=".72">At the core: research, AI automation and open-source work that feeds every pillar.</text></g>
<text class="t fade" x="72" y="634" font-size="18" font-weight="500" fill="{fg}" fill-opacity=".72" style="animation-delay:2.1s">Products are listed here when they launch. Vormela Orbit is in development.</text>
"""
    return doc(
        W, H, "Vormela Core pillars",
        "Diagram: Vormela Core framing its three pillars: ERP and Frappe (ERPNext, custom Frappe apps), "
        "SaaS (Vormela Orbit CRM, in development) and software (custom software and AI automation), above Labs at the core.",
        css, body, weights=(500, 600, 700),
    )


# ── 7. Footer: frames converge and resolve into the stacked logo ────────────
def footer(T: dict) -> str:
    W, H = 1280, 560
    fg = T["fg"]
    cx, cy = 640, 286
    frames = []
    for k in range(5, -1, -1):
        fw = 360 * 1.25 ** k
        fh = fw * 9 / 16
        frames.append(
            f'<path class="converge" d="{rect_path(cx - fw / 2, cy - fh / 2, fw, fh)}" fill="none" '
            f'stroke="{T["line"]}" stroke-width="1.5" stroke-opacity="{0.8 - k * 0.12:.2f}" '
            f'style="animation-delay:{0.2 + (5 - k) * 0.13:.2f}s"/>'
        )
    lw = 230
    lh = lw * 593.66 / 1000
    body = f"""
<rect width="{W}" height="{H}" fill="{T['bg']}"/>
<clipPath id="cv"><rect y="84" width="{W}" height="390"/></clipPath>
<g clip-path="url(#cv)">{''.join(frames)}</g>
{meta_row(T, 50, [(72, '(End)', 'start'), (232, 'Vormela Core', 'start'), (640, 'Index complete', 'start'), (1208, '(2026)', 'end')], 74)}
{logo(T['logo_primary'], cx - lw / 2, cy - lh / 2, lw, 'fade', 'animation-delay:1.1s;animation-duration:1.4s')}
<path class="draw" pathLength="1" d="M72 488H1208" stroke="{fg}" stroke-opacity=".22" style="animation-delay:1.3s"/>
<text class="t cap fade" x="72" y="528" font-size="17" fill="{fg}" fill-opacity=".72" style="animation-delay:1.6s">© 2026 Vormela Core</text>
<text class="t fade" x="640" y="530" font-size="24" font-weight="700" fill="{fg}" text-anchor="middle" style="animation-delay:1.75s">Make More Possible.</text>
<text class="t cap fade" x="1208" y="528" font-size="17" fill="{fg}" fill-opacity=".72" text-anchor="end" style="animation-delay:1.9s">vormelacore.com</text>
"""
    return doc(
        W, H, "Vormela Core — Make More Possible.",
        "Closing: nested frames converge around the stacked Vormela Core logo. Make More Possible. vormelacore.com",
        "", body, weights=(500, 700),
    )


# ── 8. Themed icons (official geometry, stroke recoloured only) ──────────────
ICONS = ["home", "database", "document", "collaboration", "growth", "external-link"]


def icon(name: str, colour: str) -> str:
    raw = (SRC / "icons" / f"vc-icon_{name}.svg").read_text()
    return raw.replace('stroke="#111315"', f'stroke="{colour}"')


# ── Build ────────────────────────────────────────────────────────────────────
def main() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / "icons").mkdir(exist_ok=True)
    written = []

    def put(rel: str, content: str) -> None:
        p = OUT / rel
        p.write_text(content)
        written.append((rel, p.stat().st_size))

    for theme, T in THEMES.items():
        put(f"hero-{theme}.svg", hero(T, theme))
        put(f"crop-band-{theme}.svg", crop_band(T))
        put(f"principles-{theme}.svg", ledger(T))
        put(f"palette-{theme}.svg", palette(T))
        put(f"ecosystem-{theme}.svg", ecosystem(T))
        put(f"footer-{theme}.svg", footer(T))
        for n, name, d1, d2 in SECTIONS:
            put(f"section-{n}-{theme}.svg", section(T, n, name, d1, d2))
        for ic in ICONS:
            put(f"icons/{ic}-{theme}.svg", icon(ic, T["fg"]))

    for rel, size in written:
        print(f"{size / 1024:7.1f} KB  profile/assets/{rel}")
    print(f"\n{len(written)} files written.")


if __name__ == "__main__":
    main()
