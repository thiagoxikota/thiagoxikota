#!/usr/bin/env python3
"""Build the README assets (hero, mark, rules) from brand tokens.

Typography is shaped with HarfBuzz and baked into SVG paths, so it
renders identically in every browser with no font dependency.

Setup:
  python3 -m venv .venv && .venv/bin/pip install fonttools uharfbuzz brotli
  mkdir -p fonts && cd fonts
  curl -sL -o Fraunces-var.ttf "https://github.com/google/fonts/raw/main/ofl/fraunces/Fraunces%5BSOFT%2CWONK%2Copsz%2Cwght%5D.ttf"
  curl -sL -o Sora-var.ttf "https://github.com/google/fonts/raw/main/ofl/sora/Sora%5Bwght%5D.ttf"
  curl -sL -o ShipporiMincho-Medium.ttf "https://github.com/google/fonts/raw/main/ofl/shipporimincho/ShipporiMincho-Medium.ttf"
Run from the repo root:
  .venv/bin/python scripts/build_assets.py

Token source of truth: xikota-design/web/styles/tokens.css (Living Bento).
Mark source: xikota-design/web/public/brand/xikota-icon-red.svg.
If an asset changes at the same path, bump ?v= in the README image URLs
or purge the camo cache, or GitHub keeps serving the stale image.
"""

import json
import os
import uharfbuzz as hb
from fontTools.ttLib import TTFont
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen
from fontTools.misc.transform import Transform
from fontTools.varLib.instancer import instantiateVariableFont

HERE = os.path.dirname(os.path.abspath(__file__))
FONTS = os.path.join(HERE, "..", "fonts")
OUT = os.path.join(HERE, "..", "assets")
os.makedirs(OUT, exist_ok=True)

# ── tokens (tokens.css) ──────────────────────────────────────────
VERMILION = "#dc000c"
VERMILION_HOT = "#ff2a1c"
GOLD = "#cfa861"
VOID = "#0b0c11"
PAPER = "#e8e4dc"
PAPER_HI = "#f3f1ea"
SUMI = "#161722"
INK2_DARK = "rgba(232,228,220,0.86)"
ON_PAPER_1 = "#1b1c26"
ON_PAPER_2 = "#4c4a45"
HAIR_DARK = "rgba(255,255,255,0.12)"
HAIR_LIGHT = "rgba(22,23,34,0.12)"
EASE_ENTRANCE = "cubic-bezier(0.22, 1, 0.36, 1)"
EASE_INOUT = "cubic-bezier(0.65, 0, 0.35, 1)"

# ── font instancing ──────────────────────────────────────────────
def make_instance(src, axes, dst):
    if os.path.exists(dst):
        return dst
    f = TTFont(src)
    instantiateVariableFont(f, axes, inplace=True)
    f.save(dst)
    return dst

fraunces_display = make_instance(
    os.path.join(FONTS, "Fraunces-var.ttf"),
    {"wght": 600, "opsz": 144, "SOFT": 0, "WONK": 0},
    os.path.join(FONTS, "Fraunces-600-144.ttf"))
fraunces_text = make_instance(
    os.path.join(FONTS, "Fraunces-var.ttf"),
    {"wght": 420, "opsz": 40, "SOFT": 0, "WONK": 0},
    os.path.join(FONTS, "Fraunces-420-40.ttf"))
sora_semibold = make_instance(
    os.path.join(FONTS, "Sora-var.ttf"),
    {"wght": 600},
    os.path.join(FONTS, "Sora-600.ttf"))
shippori = os.path.join(FONTS, "ShipporiMincho-Medium.ttf")

# ── shaping → svg path ───────────────────────────────────────────
def shape_to_path(font_path, text, size_px, tracking_em=0.0):
    """Return (d, width_px). Baseline at y=0, y grows down, x starts 0."""
    with open(font_path, "rb") as fh:
        data = fh.read()
    face = hb.Face(data)
    hbfont = hb.Font(face)
    upm = face.upem
    hbfont.scale = (upm, upm)
    buf = hb.Buffer()
    buf.add_str(text)
    buf.guess_segment_properties()
    hb.shape(hbfont, buf, {"kern": True, "liga": True})

    tt = TTFont(font_path)
    glyph_set = tt.getGlyphSet()
    glyph_order = tt.getGlyphOrder()
    scale = size_px / upm
    track = tracking_em * upm

    x_cursor = 0.0
    parts = []
    for info, pos in zip(buf.glyph_infos, buf.glyph_positions):
        gname = glyph_order[info.codepoint]
        if gname == ".notdef":
            raise ValueError(f"missing glyph in {os.path.basename(font_path)} for text {text!r}")
        spen = SVGPathPen(glyph_set, ntos=lambda v: f"{v:.1f}")
        t = Transform(scale, 0, 0, -scale, 0, 0).translate(
            x_cursor + pos.x_offset, pos.y_offset)
        glyph_set[gname].draw(TransformPen(spen, t))
        d = spen.getCommands()
        if d:
            parts.append(d)
        x_cursor += pos.x_advance + track
    width_px = x_cursor * scale
    return " ".join(parts), width_px

# ── text pieces ──────────────────────────────────────────────────
NAME = "Thiago Xikota"
KICKER = "SENIOR PRODUCT DESIGNER · FOUNDER, XIKOTA DESIGN"
TAG_PT = "Ferramentas mudam. Princípios permanecem."
TAG_EN = "Tools change. Principles remain."
TAG_JA = "ツールは変わる。原則は残る。"

name_d, name_w = shape_to_path(fraunces_display, NAME, 62)
kick_d, kick_w = shape_to_path(sora_semibold, KICKER, 13.5, tracking_em=0.18)
pt_d, pt_w = shape_to_path(fraunces_text, TAG_PT, 25)
en_d, en_w = shape_to_path(fraunces_text, TAG_EN, 25)
ja_d, ja_w = shape_to_path(shippori, TAG_JA, 23)

print(f"widths: name={name_w:.0f} kicker={kick_w:.0f} pt={pt_w:.0f} en={en_w:.0f} ja={ja_w:.0f}")

# ── the mark: 4 Mount Fujis / kanji 田 (rice field) ─────────────
# source: xikota-design/web/public/brand/xikota-icon-red.svg
PETALS = {
    "west": "M276.803 666.146C308.044 634.905 308.044 584.252 276.803 553.01L85.6611 361.869C32.0116 429.942 0 515.864 0 609.264C0 702.824 32.1229 788.88 85.9395 857.009L276.803 666.146Z",
    "south": "M471.188 736.476C439.947 705.234 389.294 705.234 358.052 736.476L166.911 927.617C234.984 981.267 320.906 1013.28 414.306 1013.28C507.866 1013.28 593.922 981.155 662.051 927.339L471.188 736.476Z",
    "east": "M529.518 547.994C498.276 579.236 498.276 629.889 529.518 661.131L720.659 852.271C774.309 784.198 806.32 698.276 806.32 604.877C806.32 511.317 774.197 425.261 720.381 357.132L529.518 547.994Z",
    "north": "M346.038 477.759C377.28 509 427.933 509 459.175 477.759L650.315 286.617C582.242 232.968 496.32 200.956 402.921 200.956C309.361 200.956 223.304 233.079 155.176 286.896L346.038 477.759Z",
}
MARK_CX, MARK_CY = 403.16, 607.118  # bbox center of the 4 paths

def mark_group(cx, cy, height_px, animate=True):
    s = height_px / 812.32
    petals = []
    slide = {"west": (26, 0), "east": (-26, 0), "north": (0, 26), "south": (0, -26)}
    for i, (k, d) in enumerate(PETALS.items()):
        cls = f' class="petal petal-{k}"' if animate else ""
        petals.append(f'<path{cls} d="{d}" fill="{VERMILION}"/>')
    inner = "\n      ".join(petals)
    return (f'<g transform="translate({cx} {cy}) scale({s:.5f}) '
            f'translate({-MARK_CX:.2f} {-MARK_CY:.2f})">\n      {inner}\n    </g>'), slide

# ── hero svg ─────────────────────────────────────────────────────
W, H = 1200, 540

def hero_svg(dark: bool) -> str:
    bg = VOID if dark else PAPER
    bg_hi = "#141520" if dark else PAPER_HI  # --graphite-2
    edge = HAIR_DARK if dark else HAIR_LIGHT
    name_fill = PAPER if dark else ON_PAPER_1
    kick_fill = INK2_DARK if dark else ON_PAPER_2
    tag_fill = INK2_DARK if dark else ON_PAPER_2
    glow_op = "0.16" if dark else "0.08"
    atm_op = "0.14" if dark else "0.08"
    mark, _ = mark_group(W / 2, 168, 132)
    cx = W / 2
    # slide distances are in the mark's local units (parent g scales by
    # ~0.1625), so 170 units ≈ 28px on screen
    slide_css = "\n".join(
        f".petal-{k} {{ animation: slide-{k} 0.9s {EASE_ENTRANCE} {0.12 + i * 0.1:.2f}s both; }}\n"
        f"@keyframes slide-{k} {{ from {{ opacity: 0; transform: translate({dx * 170}px, {dy * 170}px); }} "
        f"to {{ opacity: 1; transform: translate(0, 0); }} }}"
        for i, (k, (dx, dy)) in enumerate(
            {"west": (1, 0), "east": (-1, 0), "north": (0, 1), "south": (0, -1)}.items())
    )
    return f'''<svg width="{W}" height="{H}" viewBox="0 0 {W} {H}" fill="none" xmlns="http://www.w3.org/2000/svg" role="img" aria-label="Thiago Xikota. Senior Product Designer, founder of Xikota Design. Ferramentas mudam. Princípios permanecem. (Tools change. Principles remain.)">
  <style>
    .petal {{ transform-box: fill-box; transform-origin: center; }}
    {slide_css}
    .glow {{ animation: breathe 7s {EASE_INOUT} 1.1s infinite alternate; }}
    @keyframes breathe {{ from {{ opacity: {glow_op}; }} to {{ opacity: {float(glow_op) * 0.45:.3f}; }} }}
    .rise {{ animation: rise 1s {EASE_ENTRANCE} both; }}
    .d1 {{ animation-delay: 0.55s; }} .d2 {{ animation-delay: 0.75s; }} .d3 {{ animation-delay: 0.95s; }}
    @keyframes rise {{ from {{ opacity: 0; transform: translateY(22px); }} to {{ opacity: 1; transform: translateY(0); }} }}
    .rule-grow {{ transform-box: fill-box; transform-origin: center; animation: grow 1.1s {EASE_ENTRANCE} 0.8s both; }}
    @keyframes grow {{ from {{ opacity: 0; transform: scaleX(0.1); }} to {{ opacity: 1; transform: scaleX(1); }} }}
    .tag {{ animation: cycle 13.5s {EASE_INOUT} infinite both; }}
    .tag-pt {{ animation-delay: 1.2s; }} .tag-en {{ animation-delay: 5.7s; }} .tag-ja {{ animation-delay: 10.2s; }}
    @keyframes cycle {{ 0% {{ opacity: 0; }} 4% {{ opacity: 1; }} 29% {{ opacity: 1; }} 33.33% {{ opacity: 0; }} 100% {{ opacity: 0; }} }}
    @media (prefers-reduced-motion: reduce) {{
      * {{ animation: none !important; }}
      .tag-en, .tag-ja {{ opacity: 0; }}
    }}
  </style>
  <defs>
    <radialGradient id="atm" cx="78%" cy="-8%" r="80%">
      <stop offset="0%" stop-color="{VERMILION}" stop-opacity="0.14"/>
      <stop offset="60%" stop-color="{VERMILION}" stop-opacity="0"/>
    </radialGradient>
    <radialGradient id="atm2" cx="-4%" cy="30%" r="60%">
      <stop offset="0%" stop-color="{GOLD}" stop-opacity="0.07"/>
      <stop offset="60%" stop-color="{GOLD}" stop-opacity="0"/>
    </radialGradient>
    <radialGradient id="ghalo" cx="50%" cy="50%" r="50%">
      <stop offset="0%" stop-color="{VERMILION_HOT}" stop-opacity="0.55"/>
      <stop offset="100%" stop-color="{VERMILION}" stop-opacity="0"/>
    </radialGradient>
    <linearGradient id="card" x1="0" y1="0" x2="0" y2="1">
      <stop offset="0%" stop-color="{bg_hi}"/>
      <stop offset="100%" stop-color="{bg}"/>
    </linearGradient>
  </defs>

  <rect x="1" y="1" width="{W - 2}" height="{H - 2}" rx="28" fill="url(#card)" stroke="{edge}"/>
  <rect x="1" y="1" width="{W - 2}" height="{H - 2}" rx="28" fill="url(#atm)"/>
  <rect x="1" y="1" width="{W - 2}" height="{H - 2}" rx="28" fill="url(#atm2)"/>

  <ellipse class="glow" cx="{cx}" cy="170" rx="190" ry="150" fill="url(#ghalo)" opacity="{glow_op}"/>

  <!-- the mark: four Mount Fujis drawing the kanji 田 (rice field) -->
  {mark}

  <!-- position lives on the outer g (attribute); animation on the inner g
       (CSS transform would override an attribute on the same element) -->
  <g transform="translate({cx - name_w / 2} 330)"><g class="rise d1">
    <path d="{name_d}" fill="{name_fill}"/>
  </g></g>

  <rect class="rule-grow" x="{cx - 70}" y="358" width="140" height="1.5" fill="{GOLD}" opacity="0.6"/>

  <g transform="translate({cx - kick_w / 2} 394)"><g class="rise d2">
    <path d="{kick_d}" fill="{kick_fill}"/>
  </g></g>

  <g transform="translate({cx - pt_w / 2} 466)"><g class="tag tag-pt"><path d="{pt_d}" fill="{tag_fill}"/></g></g>
  <g transform="translate({cx - en_w / 2} 466)"><g class="tag tag-en" opacity="0"><path d="{en_d}" fill="{tag_fill}"/></g></g>
  <g transform="translate({cx - ja_w / 2} 464)"><g class="tag tag-ja" opacity="0"><path d="{ja_d}" fill="{tag_fill}"/></g></g>
</svg>
'''

# ── rotating mark (footer): 田 turns 45° and reveals the X ──────
def mark_rotate_svg() -> str:
    mark, _ = mark_group(120, 120, 118, animate=False)
    return f'''<svg width="240" height="240" viewBox="0 0 240 240" fill="none" xmlns="http://www.w3.org/2000/svg" role="img" aria-label="The Xikota mark rotating between the kanji ta (rice field) and the letter X">
  <style>
    .spin {{ transform-origin: 120px 120px; animation: taX 11s {EASE_INOUT} infinite; }}
    @keyframes taX {{ 0% {{ transform: rotate(0deg); }} 36% {{ transform: rotate(0deg); }} 48% {{ transform: rotate(45deg); }} 86% {{ transform: rotate(45deg); }} 98% {{ transform: rotate(0deg); }} 100% {{ transform: rotate(0deg); }} }}
    @media (prefers-reduced-motion: reduce) {{ .spin {{ animation: none; }} }}
  </style>
  <g class="spin">
    {mark}
  </g>
</svg>
'''

# ── section rule ─────────────────────────────────────────────────
def rule_svg(dark: bool) -> str:
    hair = HAIR_DARK if dark else HAIR_LIGHT
    return f'''<svg width="1200" height="24" viewBox="0 0 1200 24" fill="none" xmlns="http://www.w3.org/2000/svg" aria-hidden="true">
  <line x1="0" y1="12" x2="576" y2="12" stroke="{hair}" stroke-width="1"/>
  <rect x="596" y="8" width="8" height="8" transform="rotate(45 600 12)" fill="{GOLD}" opacity="0.65"/>
  <line x1="624" y1="12" x2="1200" y2="12" stroke="{hair}" stroke-width="1"/>
</svg>
'''

files = {
    "hero-dark.svg": hero_svg(dark=True),
    "hero-light.svg": hero_svg(dark=False),
    "mark.svg": mark_rotate_svg(),
    "rule-dark.svg": rule_svg(dark=True),
    "rule-light.svg": rule_svg(dark=False),
}
for name, content in files.items():
    path = os.path.join(OUT, name)
    with open(path, "w") as fh:
        fh.write(content)
    print(f"{name}: {os.path.getsize(path) / 1024:.1f} KB")
