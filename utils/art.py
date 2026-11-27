"""Teduh's illustrated look: palette, global CSS, and inline SVG scenes.

The visual metaphor: a tree to shelter under (the Teduh canopy), and the
"weather" of your mind. Each model is a cloud; a cloud that rains is a model
that sees signs of depression. Whatever the weather, the warm dot (you) stays
dry under the canopy.

Streamlit's theme tokens are not exposed as CSS variables outside custom
components, so colors come from Python and switch with the light/dark theme.
All scenes are decorative (aria-hidden) and their meaning is always repeated in
plain text next to them. Animations stop under prefers-reduced-motion.
"""

from __future__ import annotations

import base64
import re
from string import Template

import streamlit as st

from utils.brand import is_dark

CANOPY = "M104 284C104 186 172 116 256 116C340 116 408 186 408 284Q408 300 392 300H120Q104 300 104 284Z"
VEINS = "M256 292V172M256 238L216 204M256 264L298 228"

LIGHT = {
    "bg": "#FFFAF2",
    "paper": "#FFFFFF",
    "cream": "#FFF3E3",
    "ink": "#3B3A36",
    "soft": "#62574C",
    "line": "#F0E2CF",
    "leaf": "#6E9A74",
    "leaf_deep": "#557F5C",
    "accent_ink": "#3F6445",
    "warm_ink": "#A8571A",
    "leaf_tint": "#E6F0E3",
    "warm": "#F0A04B",
    "warm_tint": "#FFE6C9",
    "lilac_tint": "#ECE8F7",
    "hill": "#D9E7CF",
    "hill2": "#C7DCBB",
    "sky_top": "#FFE3C2",
    "sky_bottom": "#FFF6EA",
    "cloud": "#FFFFFF",
    "rain_cloud": "#9AA7AE",
    "drop": "#6F9BBE",
    "shadow": "rgba(92, 74, 52, .12)",
}
DARK = {
    "bg": "#2F3A33",
    "paper": "#38453D",
    "cream": "#3E4C43",
    "ink": "#F3ECE4",
    "soft": "#D6CDC2",
    "line": "#4B5B50",
    "leaf": "#9CC3A0",
    "leaf_deep": "#557F5C",
    "accent_ink": "#B5D6B8",
    "warm_ink": "#F0A04B",
    "leaf_tint": "#3E5244",
    "warm": "#F0A04B",
    "warm_tint": "#5A4A37",
    "lilac_tint": "#47465A",
    "hill": "#3E4D43",
    "hill2": "#46584C",
    "sky_top": "#24302A",
    "sky_bottom": "#33413A",
    "cloud": "#A7B3AC",
    "rain_cloud": "#4A5650",
    "drop": "#8DB3DD",
    "shadow": "rgba(0, 0, 0, .28)",
}


def palette() -> dict[str, str]:
    return DARK if is_dark() else LIGHT


def md_bold(text: str) -> str:
    """Tiny Markdown -> HTML for the copy we write ourselves (**bold** only)."""
    return re.sub(r"\*\*(.+?)\*\*", r"<b>\1</b>", text)


# --------------------------------------------------------------------------- #
# Global CSS
# --------------------------------------------------------------------------- #
_CSS = Template(
    """
<style>
/* ---------- motion ---------- */
@keyframes td-drift { from { transform: translateX(-24px) } to { transform: translateX(24px) } }
@keyframes td-sway  { 0%,100% { transform: rotate(-1.6deg) } 50% { transform: rotate(1.6deg) } }
@keyframes td-breathe { 0%,100% { transform: scale(1) } 50% { transform: scale(1.08) } }
@keyframes td-fall {
  0%   { transform: translate(0,-20px) rotate(0deg); opacity: 0 }
  10%  { opacity: .9 }
  100% { transform: translate(-60px, 260px) rotate(220deg); opacity: 0 }
}
@keyframes td-rain { 0% { transform: translateY(0); opacity: 0 } 15% { opacity: .9 } 100% { transform: translateY(58px); opacity: 0 } }
@keyframes td-pulse { 0%,100% { opacity: .35 } 50% { opacity: 1 } }
@keyframes td-pop { 0% { transform: scale(.3); opacity: 0 } 70% { transform: scale(1.12) } 100% { transform: scale(1); opacity: 1 } }
@keyframes td-rise { from { transform: translateY(14px); opacity: 0 } to { transform: none; opacity: 1 } }

.td-drift  { animation: td-drift 14s ease-in-out infinite alternate }
.td-drift.slow { animation-duration: 22s }
.td-sway   { transform-box: fill-box; transform-origin: 50% 100%; animation: td-sway 7s ease-in-out infinite }
.td-breathe{ transform-box: fill-box; transform-origin: center; animation: td-breathe 4.5s ease-in-out infinite }
.td-fall   { animation: td-fall 9s linear infinite }
.td-rain   { animation: td-rain 1.1s linear infinite }
.td-pulse  { animation: td-pulse 1.8s ease-in-out infinite }
.td-pop    { transform-box: fill-box; transform-origin: center; animation: td-pop .6s cubic-bezier(.2,.8,.3,1.2) both }
.td-rise   { animation: td-rise .7s ease-out both }

@media (prefers-reduced-motion: reduce) {
  .td-drift, .td-sway, .td-breathe, .td-fall, .td-rain, .td-pulse, .td-pop, .td-rise { animation: none !important }
}

/* the hidden theme watcher (utils/theme_watch.py) takes no space */
.st-key-td_theme_watch { display: none !important }

/* ---------- readable captions ----------
   Streamlit draws every st.caption (and radio caption) as body text at opacity .6,
   which lands around 3.5:1 on cream. Use the palette's soft ink at full opacity
   instead (6.8:1 light, 7.5:1 dark). */
[data-testid="stCaptionContainer"] { opacity: 1 !important; color: $soft !important }

/* ---------- illustrated cards rendered with st.html ---------- */
.td-scene { position: relative; border-radius: 28px; overflow: hidden;
  box-shadow: 0 18px 40px -22px $shadow; background: $sky_bottom }
.td-scene svg { display: block; width: 100%; height: auto }
.td-hero-text { position: absolute; left: 6%; top: 10%; width: 52%; color: $ink }
.td-eyebrow { font: 700 .78rem/1 'DM Sans', sans-serif; letter-spacing: .14em;
  text-transform: uppercase; color: $accent_ink; opacity: .95 }
.td-hero-text h1 { font: 700 clamp(1.7rem, 3.6vw, 2.6rem)/1.08 'DM Sans', sans-serif;
  margin: .55rem 0 .7rem; color: $ink; padding: 0 }
.td-hero-text p { font-size: 1rem; line-height: 1.55; color: $soft; margin: 0 }
@media (max-width: 640px) {
  .td-hero-text { position: static; width: auto; padding: 1.2rem 1.3rem 0 }
}

.td-chip { display: inline-flex; gap: .4rem; align-items: center; padding: .28rem .75rem;
  border-radius: 999px; font: 600 .82rem/1.3 'Nunito', sans-serif;
  background: $cream; color: $ink; border: 1px solid $line }
.td-chip.warm { background: $warm_tint }
.td-chip.leaf { background: $leaf_tint }

.td-qnum { font: 800 3rem/0.9 'DM Sans', sans-serif; color: $warm_ink; flex: none }
.td-title { font: 700 1.45rem/1.2 'DM Sans', sans-serif; color: $ink; margin: .2rem 0 .1rem }
.td-sub { color: $soft; font-size: .95rem; margin: 0 }

.td-cloud-labels { position: absolute; left: 0; right: 0; top: 4%; display: grid;
  grid-template-columns: repeat(3, 1fr); text-align: center; pointer-events: none }
.td-cloud-labels b { display: block; font: 700 .95rem/1.2 'DM Sans', sans-serif; color: $ink }
.td-cloud-labels span { display: inline-block; margin-top: 3px; padding: 1px 10px; border-radius: 999px;
  font-size: .8rem; font-weight: 700 }
.td-cloud-labels .rain { background: #DCE6EE; color: #3E5F78 }
.td-cloud-labels .sun { background: #FFE6C9; color: #8A5A1E }

/* sticky notes */
.td-notes { display: grid; grid-template-columns: repeat(auto-fit, minmax(190px, 1fr));
  gap: 18px; padding: 6px 4px 4px }
.td-note { position: relative; padding: 26px 18px 18px; border-radius: 6px 6px 18px 6px;
  color: #3B3A36; font-size: .95rem; line-height: 1.5;
  box-shadow: 0 10px 22px -14px rgba(60,45,25,.45) }
.td-note::before { content: ""; position: absolute; top: -9px; left: 50%; width: 70px; height: 20px;
  transform: translateX(-50%) rotate(-3deg); background: rgba(255,255,255,.55);
  box-shadow: 0 1px 3px rgba(0,0,0,.08); border-radius: 2px }
.td-note b { display: block; font: 700 1rem/1.3 'DM Sans', sans-serif; margin-bottom: .35rem }
.td-note:nth-child(1) { background: #E3EEDD; transform: rotate(-1.6deg) }
.td-note:nth-child(2) { background: #FFE4C4; transform: rotate(1.2deg) }
.td-note:nth-child(3) { background: #F3EBDD; transform: rotate(-.6deg) }

/* soft callout */
.td-callout { display: flex; gap: 16px; align-items: flex-start; padding: 18px 20px;
  border-radius: 22px; background: $warm_tint; color: $ink; border: 1px dashed $warm }
.td-callout b { font-family: 'DM Sans', sans-serif }

/* steps / legend rows */
.td-steps { display: grid; grid-template-columns: repeat(3, 1fr); gap: 14px; margin-top: 6px }
.td-step { background: $paper; border: 1px solid $line; border-radius: 20px; padding: 16px 16px 14px }
.td-step .n { display: inline-grid; place-items: center; width: 30px; height: 30px; border-radius: 50%;
  background: $leaf_tint; color: $accent_ink; font: 700 .95rem 'DM Sans', sans-serif; margin-bottom: 8px }
.td-step b { display: block; font: 700 1rem/1.3 'DM Sans', sans-serif; color: $ink }
.td-step span { color: $soft; font-size: .9rem; line-height: 1.45 }
@media (max-width: 640px) { .td-steps { grid-template-columns: 1fr } }

.td-section { font: 700 1.25rem/1.2 'DM Sans', sans-serif; color: $ink; margin: .6rem 0 .1rem;
  display: flex; align-items: center; gap: .55rem }
.td-section .dot { width: 10px; height: 10px; border-radius: 50%; background: $warm; flex: none }

/* ---------- keyed Streamlit containers ---------- */
/* pinned paper cards on the home page */
[class*="st-key-pin-"] { padding: 22px 18px 16px !important; border-radius: 10px 10px 22px 10px;
  border: none !important; box-shadow: 0 14px 26px -18px $shadow; transition: transform .25s ease, box-shadow .25s ease;
  position: relative }
[class*="st-key-pin-"]::before { content: ""; position: absolute; top: -8px; left: 50%; width: 64px; height: 18px;
  transform: translateX(-50%) rotate(2deg); background: rgba(255,255,255,.6); border-radius: 2px;
  box-shadow: 0 1px 3px rgba(0,0,0,.08) }
[class*="st-key-pin-"]:hover { transform: translateY(-4px) rotate(0deg) !important;
  box-shadow: 0 20px 30px -18px $shadow }
.st-key-pin-tes   { background: $leaf_tint;  transform: rotate(-1.2deg) }
.st-key-pin-batch { background: $warm_tint;  transform: rotate(.9deg) }
.st-key-pin-akurat{ background: $lilac_tint; transform: rotate(-.5deg) }

/* the big call-to-action */
.st-key-home_start button, .st-key-start button, .st-key-next button, .st-key-finish button {
  padding: .8rem 1.6rem !important; font-weight: 700 !important; font-size: 1.02rem !important;
  box-shadow: 0 10px 20px -10px rgba(85,127,92,.8); transition: transform .2s ease, box-shadow .2s ease }
.st-key-home_start button:hover, .st-key-start button:hover, .st-key-next button:hover, .st-key-finish button:hover {
  transform: translateY(-2px); box-shadow: 0 14px 24px -10px rgba(85,127,92,.9) }

/* question card */
.st-key-qcard { background: $paper; border: 1px solid $line !important; border-radius: 28px !important;
  padding: 26px 26px 22px !important; box-shadow: 0 18px 40px -28px $shadow }

/* radio options -> choice cards */
[class*="st-key-q_"] { width: 100% !important }
/* every option card has the same width and height, on every question */
[class*="st-key-q_"] [role="radiogroup"] { display: grid !important;
  grid-template-columns: repeat(2, minmax(0, 1fr)); grid-auto-rows: minmax(112px, 1fr);
  align-items: stretch !important; gap: 14px; width: 100% }
@media (max-width: 640px) { [class*="st-key-q_"] [role="radiogroup"] { grid-template-columns: 1fr } }
[class*="st-key-q_"] [role="radiogroup"] > div { position: relative; margin: 0 !important;
  box-sizing: border-box; height: 100%; display: flex; flex-direction: column; justify-content: center;
  padding: 16px 44px 14px 18px; border-radius: 18px; background: $bg; border: 2px solid $line;
  transition: transform .18s ease, border-color .18s ease, background .18s ease, box-shadow .18s ease }
[class*="st-key-q_"] [role="radiogroup"] > div:hover { transform: translateY(-2px);
  border-color: $leaf; box-shadow: 0 10px 18px -14px $shadow }
[class*="st-key-q_"] [role="radiogroup"] > div:has(input:checked) { border-color: $leaf_deep;
  background: $leaf_tint; box-shadow: 0 12px 22px -16px rgba(85,127,92,.9) }
[class*="st-key-q_"] [role="radiogroup"] > div:has(input:checked)::after { content: "✓"; position: absolute;
  top: 12px; right: 14px; width: 24px; height: 24px; border-radius: 50%; display: grid; place-items: center;
  background: $leaf_deep; color: #fff; font-size: .8rem; font-weight: 800 }
[class*="st-key-q_"] [role="radiogroup"] > div:has(input:focus-visible) { outline: 3px solid $warm; outline-offset: 2px }
/* make the whole card clickable, not just the label text */
[class*="st-key-q_"] [data-testid="stRadioOption"]::after { content: ""; position: absolute; inset: 0; border-radius: 18px }
[class*="st-key-q_"] [data-testid="stRadioOption"] p { font: 700 1.05rem/1.3 'DM Sans', sans-serif; color: $ink }
[class*="st-key-q_"] [data-testid="stRadioOption"] > div > div:first-child { display: none }
[class*="st-key-q_"] [data-testid="stRadioCaption"] { padding-left: 0 !important; margin-top: .25rem }
[class*="st-key-q_"] [data-testid="stRadioCaption"] p { color: $soft !important; font-size: .9rem; line-height: 1.45 }
[class*="st-key-q_"] input[type="number"] { font: 700 1.6rem/1.2 'DM Sans', sans-serif !important; padding: .55rem .8rem !important }
</style>
"""
)


def inject_css() -> None:
    """Add Teduh's global styles.

    Every colour is written as `light-dark(<light>, <dark>)`, which the browser
    resolves from the app's `color-scheme`. Streamlit flips that property the
    moment the viewer changes the theme, so text and cards re-colour instantly,
    with no rerun and no dependency on which mode Python thinks is active.
    """
    tokens = {k: f"light-dark({LIGHT[k]}, {DARK[k]})" for k in LIGHT}
    st.html(_CSS.substitute(tokens))


# --------------------------------------------------------------------------- #
# SVG building blocks
# --------------------------------------------------------------------------- #
def _mark(p: dict, x: float, y: float, scale: float, cls: str = "", dot_cls: str = "") -> str:
    """The Teduh canopy + veins + warm dot, placed with its canopy-bottom at (x, y)."""
    vein = p["cream"] if p is LIGHT else p["bg"]
    return (
        f'<g transform="translate({x} {y}) scale({scale}) translate(-256 -300)">'
        f'<g class="{cls}"><path d="{CANOPY}" fill="{p["leaf"]}"/>'
        f'<path d="{VEINS}" fill="none" stroke="{vein}" stroke-width="14" '
        f'stroke-linecap="round" stroke-linejoin="round"/></g>'
        f'<circle class="{dot_cls}" cx="256" cy="372" r="40" fill="{p["warm"]}"/></g>'
    )


def _cloud(x: float, y: float, s: float, fill: str, cls: str = "") -> str:
    """A puffy cloud. Position lives on the outer <g>, animation on the inner one:
    a CSS transform would otherwise replace the SVG transform attribute."""
    puff = (
        '<ellipse cx="0" cy="0" rx="46" ry="26"/><circle cx="-22" cy="-14" r="22"/>'
        '<circle cx="12" cy="-22" r="28"/><circle cx="38" cy="-4" r="18"/>'
    )
    return (
        f'<g transform="translate({x} {y}) scale({s})"><g class="{cls}">'
        f'<g transform="translate(0 7)" fill="rgba(120,96,70,.13)">{puff}</g>'
        f'<g fill="{fill}">{puff}</g></g></g>'
    )


def _leaf(x: float, y: float, r: float, fill: str, cls: str = "", style: str = "") -> str:
    return (
        f'<g class="{cls}" style="{style}"><ellipse cx="{x}" cy="{y}" rx="{r * 0.55}" ry="{r}" '
        f'fill="{fill}" transform="rotate(35 {x} {y})"/></g>'
    )


_SVG_ANIM = """
@keyframes d { from { transform: translateX(-24px) } to { transform: translateX(24px) } }
@keyframes s { 0%,100% { transform: rotate(-1.6deg) } 50% { transform: rotate(1.6deg) } }
@keyframes b { 0%,100% { transform: scale(1) } 50% { transform: scale(1.08) } }
@keyframes f { 0% { transform: translate(0,-20px) rotate(0); opacity: 0 } 10% { opacity: .9 }
  100% { transform: translate(-60px,260px) rotate(220deg); opacity: 0 } }
@keyframes r { 0% { transform: translateY(0); opacity: 0 } 15% { opacity: .9 } 100% { transform: translateY(58px); opacity: 0 } }
@keyframes p { 0%,100% { opacity: .35 } 50% { opacity: 1 } }
@keyframes o { 0% { transform: scale(.3); opacity: 0 } 70% { transform: scale(1.12) } 100% { transform: scale(1); opacity: 1 } }
.td-drift { animation: d 14s ease-in-out infinite alternate }
.td-drift.slow { animation-duration: 22s }
.td-sway { transform-box: fill-box; transform-origin: 50% 100%; animation: s 7s ease-in-out infinite }
.td-breathe { transform-box: fill-box; transform-origin: center; animation: b 4.5s ease-in-out infinite }
.td-fall { animation: f 9s linear infinite }
.td-rain { animation: r 1.1s linear infinite }
.td-pulse { animation: p 1.8s ease-in-out infinite }
.td-pop { transform-box: fill-box; transform-origin: center; animation: o .6s cubic-bezier(.2,.8,.3,1.2) both }
@media (prefers-reduced-motion: reduce) { * { animation: none !important } }
"""


def _svg(view_box: str, body: str, label: str = "") -> str:
    """SVG painted as a CSS background: st.html (DOMPurify) strips <svg> and data-URI
    <img> tags, but keeps inline styles. CSS animations inside the SVG still run.

    Text never goes inside these SVGs (an SVG image cannot use the page's web fonts),
    so every scene's meaning is written in HTML next to it; `label` becomes alt text.
    """
    svg = (
        f'<svg viewBox="{view_box}" xmlns="http://www.w3.org/2000/svg">'
        f"<style>{_SVG_ANIM}</style>{body}</svg>"
    )
    data = base64.b64encode(svg.encode("utf-8")).decode("ascii")
    _, _, w, h = view_box.split()
    a11y = f'role="img" aria-label="{label}"' if label else 'aria-hidden="true"'
    return (
        f'<div {a11y} style="width:100%;aspect-ratio:{w}/{h};'
        f"background:url('data:image/svg+xml;base64,{data}') center/100% 100% no-repeat\"></div>"
    )


def _sky(p: dict, w: int, h: int, top: str | None = None, bottom: str | None = None, gid: str = "sky") -> str:
    return (
        f'<defs><linearGradient id="{gid}" x1="0" y1="0" x2="0" y2="1">'
        f'<stop offset="0" stop-color="{top or p["sky_top"]}"/>'
        f'<stop offset="1" stop-color="{bottom or p["sky_bottom"]}"/></linearGradient></defs>'
        f'<rect width="{w}" height="{h}" fill="url(#{gid})"/>'
    )


# --------------------------------------------------------------------------- #
# Scenes
# --------------------------------------------------------------------------- #
MOON = "#F3E7C9"


def _sky_light(p: dict, cx: float, cy: float) -> str:
    """The sun by day; a crescent moon and a few twinkling stars in dark mode."""
    if p is not DARK:
        return (
            f'<circle cx="{cx}" cy="{cy}" r="120" fill="{p["warm"]}" opacity=".10"/>'
            f'<circle cx="{cx}" cy="{cy}" r="46" fill="{p["warm"]}" opacity=".85" class="td-breathe"/>'
        )
    stars = "".join(
        f'<circle class="td-pulse" style="animation-delay:{d}s" cx="{x}" cy="{y}" r="{r}" fill="{MOON}"/>'
        for x, y, r, d in [(560, 70, 2.4, 0), (640, 150, 1.8, .6), (720, 46, 2, 1.1),
                           (812, 196, 1.6, .3), (960, 210, 2.2, .9), (500, 140, 1.6, 1.4)]
    )
    return (
        # a soft glow, then the crescent: a full disc with a shifted disc cut out
        '<defs><radialGradient id="moonglow">'
        f'<stop offset="0" stop-color="{MOON}" stop-opacity=".22"/>'
        f'<stop offset="1" stop-color="{MOON}" stop-opacity="0"/></radialGradient>'
        '<mask id="crescent"><rect width="1000" height="1000" fill="#fff"/>'
        f'<circle cx="{cx + 20}" cy="{cy - 14}" r="40" fill="#000"/></mask></defs>'
        f'<circle cx="{cx}" cy="{cy}" r="120" fill="url(#moonglow)"/>'
        f'<g class="td-breathe"><circle cx="{cx}" cy="{cy}" r="46" fill="{MOON}" mask="url(#crescent)"/></g>'
        + stars
    )


def hero_scene(eyebrow: str, title: str, text: str) -> str:
    """Home hero: a quiet hill with the Teduh tree, drifting clouds, falling leaves."""
    p = palette()
    w, h = 1000, 520
    falling = "".join(
        _leaf(x, y, 9, p["leaf"], "td-fall", f"animation-delay:{d}s")
        for x, y, d in [(760, 220, 0), (820, 200, 2.6), (700, 240, 5.1), (880, 230, 7.2)]
    )
    body = (
        _sky(p, w, h, gid="hero-sky")
        + _sky_light(p, 890, 96)
        + _cloud(700, 118, 0.85, p["cloud"], "td-drift")
        + _cloud(590, 60, 0.55, p["cloud"], "td-drift slow")
        + f'<path d="M0 452 C 220 410 420 430 600 424 S 900 386 1000 396 V520 H0Z" fill="{p["hill2"]}"/>'
        + f'<path d="M0 490 C 260 450 520 476 700 462 S 930 452 1000 458 V520 H0Z" fill="{p["hill"]}"/>'
        + f'<ellipse cx="790" cy="470" rx="104" ry="10" fill="{p["shadow"]}"/>'
        + _mark(p, 790, 400, 0.72, "td-sway", "td-breathe")
        + falling
    )
    return (
        f'<div class="td-scene td-rise">{_svg(f"0 0 {w} {h}", body)}'
        f'<div class="td-hero-text"><div class="td-eyebrow">{eyebrow}</div>'
        f"<h1>{title}</h1><p>{md_bold(text)}</p></div></div>"
    )


def growth_tree(answered: int, current: int, total: int) -> str:
    """Quiz progress: one leaf per question grows on the canopy."""
    p = palette()
    w, h = 520, 190
    cx, cy = 260, 160
    spots = [(-150, -38), (-108, -92), (-46, -122), (46, -122), (108, -92), (150, -38)][:total]
    leaves = []
    for i, (dx, dy) in enumerate(spots):
        x, y = cx + dx, cy + dy
        angle = dx * 0.35
        if i < answered:
            leaves.append(
                f'<ellipse class="td-pop" style="animation-delay:{i * 0.05}s" cx="{x}" cy="{y}" rx="17" ry="28" '
                f'fill="{p["leaf"]}" transform="rotate({angle} {x} {y})"/>'
            )
        elif i == current:
            leaves.append(
                f'<ellipse class="td-pulse" cx="{x}" cy="{y}" rx="17" ry="28" fill="{p["warm"]}" '
                f'opacity=".8" transform="rotate({angle} {x} {y})"/>'
            )
        else:
            leaves.append(
                f'<ellipse cx="{x}" cy="{y}" rx="17" ry="28" fill="none" stroke="{p["leaf"]}" '
                f'stroke-width="2.5" stroke-dasharray="5 6" opacity=".55" transform="rotate({angle} {x} {y})"/>'
            )
    branches = "".join(
        f'<path d="M{cx} {cy} Q {cx + dx * 0.45} {cy + dy * 0.2} {cx + dx * 0.82} {cy + dy * 0.82}" '
        f'stroke="{p["soft"]}" stroke-width="5" fill="none" stroke-linecap="round" opacity=".55"/>'
        for dx, dy in spots
    )
    body = (
        f'<path d="M{cx} {h} V{cy}" stroke="{p["soft"]}" stroke-width="9" stroke-linecap="round" opacity=".6"/>'
        + branches
        + "".join(leaves)
    )
    label = f"Pohonmu: {answered} dari {total} daun sudah tumbuh"
    return f'<div class="td-rise" style="max-width:520px;margin:0 auto">{_svg(f"0 0 {w} {h}", body, label)}</div>'


WEATHER = {
    0: ("Cerah", "#FFE3C2", "#FFF6EA"),
    1: ("Cerah berawan", "#FCE7CF", "#FFF6EA"),
    2: ("Mendung, gerimis", "#D9DEDF", "#F1EEE8"),
    3: ("Hujan", "#BCC6CB", "#E6E6E2"),
}
WEATHER_DARK = {
    0: ("Cerah", "#2A3A31", "#34443A"),
    1: ("Cerah berawan", "#2A3832", "#33413A"),
    2: ("Mendung, gerimis", "#252E2E", "#2F3A36"),
    3: ("Hujan", "#1F2628", "#2B3432"),
}


def weather_name(votes: int) -> str:
    return WEATHER[votes][0]


def weather_scene(model_votes: list[tuple[str, bool]]) -> str:
    """Result scene: one cloud per model; raining clouds saw signs of depression.

    The warm dot always stays dry under the canopy.
    """
    p = palette()
    votes = sum(v for _, v in model_votes)
    name, top, bottom = (WEATHER_DARK if p is DARK else WEATHER)[votes]
    w, h = 760, 430
    xs = [150, 380, 610]
    clouds, labels = [], []
    for (model, rains), x in zip(model_votes, xs):
        fill = p["rain_cloud"] if rains else p["cloud"]
        clouds.append(_cloud(x, 120, 1.05, fill, "td-drift slow"))
        if rains:
            for k, dx in enumerate([-26, -6, 14, 34]):
                clouds.append(
                    f'<line class="td-rain" style="animation-delay:{(k * 0.27 + x / 1000):.2f}s" '
                    f'x1="{x + dx}" y1="152" x2="{x + dx - 5}" y2="170" stroke="{p["drop"]}" '
                    'stroke-width="4" stroke-linecap="round"/>'
                )
        tag = "hujan" if rains else "cerah"
        labels.append(
            f'<div><b>{model}</b><span class="{"rain" if rains else "sun"}">{tag}</span></div>'
        )
    sun = (
        f'<circle cx="680" cy="190" r="34" fill="{p["warm"]}" opacity="{0.85 if votes < 2 else 0.25}" class="td-breathe"/>'
        if votes < 3
        else ""
    )
    body = (
        _sky(p, w, h, top, bottom, gid="wx-sky")
        + sun
        + "".join(clouds)
        + f'<path d="M0 372 C 200 338 420 356 560 350 S 700 340 760 344 V430 H0Z" fill="{p["hill"]}"/>'
        + f'<ellipse cx="380" cy="372" rx="130" ry="12" fill="{p["shadow"]}"/>'
        + _mark(p, 380, 318, 0.86, "td-sway", "td-breathe")
    )
    label = f"Cuaca hatimu: {name}. " + ", ".join(
        f"{m} {'melihat tanda depresi' if v else 'tidak melihat tanda depresi'}" for m, v in model_votes
    )
    return (
        f'<div class="td-scene td-rise">{_svg(f"0 0 {w} {h}", body, label)}'
        f'<div class="td-cloud-labels">{"".join(labels)}</div></div>'
    )


def voting_explainer() -> str:
    """Three small clouds -> one canopy: the 2-of-3 rule as a picture."""
    p = palette()
    w, h = 720, 150
    body = (
        _cloud(130, 70, 0.75, p["rain_cloud"], "td-drift")
        + _cloud(360, 60, 0.75, p["rain_cloud"], "td-drift slow")
        + _cloud(590, 70, 0.75, p["cloud"], "td-drift")
        + "".join(
            f'<line class="td-rain" style="animation-delay:{d}s" x1="{x}" y1="96" x2="{x - 4}" y2="110" '
            f'stroke="{p["drop"]}" stroke-width="4" stroke-linecap="round"/>'
            for x, d in [(120, 0), (140, 0.4), (350, 0.2), (372, 0.6)]
        )
    )
    img = _svg(f"0 0 {w} {h}", body, "Contoh voting: dua dari tiga awan hujan")
    return (
        f'<div class="td-scene" style="background:{p["sky_bottom"]}">{img}'
        '<div class="td-cloud-labels" style="position:static;padding:0 0 14px">'
        '<div><b>Random Forest</b><span class="rain">hujan</span></div>'
        '<div><b>Decision Tree</b><span class="rain">hujan</span></div>'
        '<div><b>Logistic Regression</b><span class="sun">cerah</span></div></div>'
        '<div style="text-align:center;padding:0 0 16px"><span class="td-chip warm">'
        "2 dari 3 awan hujan → hasilnya <b>&nbsp;terindikasi depresi</b></span></div></div>"
    )


def banner(kind: str) -> str:
    """Small illustrated strip for the batch and comparison pages."""
    p = palette()
    w, h = 1000, 170
    if kind == "batch":  # a little grove: many friends, each under their own tree
        trees = "".join(
            _mark(p, x, 120, s, "td-sway" if i % 2 else "", "")
            for i, (x, s) in enumerate([(120, .28), (250, .36), (390, .3), (530, .4), (680, .32), (820, .37), (930, .27)])
        )
        body = (
            _sky(p, w, h, gid="b-sky")
            + _cloud(300, 40, .5, p["cloud"], "td-drift")
            + _cloud(760, 34, .4, p["cloud"], "td-drift slow")
            + f'<path d="M0 140 C 300 110 600 130 1000 112 V170 H0Z" fill="{p["hill"]}"/>'
            + trees
        )
    else:  # comparison: three clouds over one tree
        body = (
            _sky(p, w, h, gid="c-sky")
            + _cloud(330, 54, .6, p["cloud"], "td-drift")
            + _cloud(500, 40, .6, p["rain_cloud"], "td-drift slow")
            + _cloud(670, 54, .6, p["cloud"], "td-drift")
            + f'<path d="M0 150 C 300 128 700 138 1000 126 V170 H0Z" fill="{p["hill"]}"/>'
            + _mark(p, 500, 134, .3, "td-sway", "td-breathe")
        )
    return f'<div class="td-scene td-rise" style="border-radius:24px">{_svg(f"0 0 {w} {h}", body)}</div>'


def heart_icon() -> str:
    p = palette()
    return '<div style="flex:0 0 52px;width:52px">' + _svg(
        "0 0 48 48",
        f'<circle cx="24" cy="24" r="24" fill="{p["warm"]}" opacity=".25"/>'
        f'<path d="M24 35s-10-6.2-10-13a5.6 5.6 0 0 1 10-3.4A5.6 5.6 0 0 1 34 22c0 6.8-10 13-10 13z" fill="{p["warm"]}"/>',
    ) + "</div>"


def section(title: str) -> None:
    st.html(f'<div class="td-section"><span class="dot"></span>{title}</div>')
