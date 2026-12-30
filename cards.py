#!/usr/bin/env python3
"""Draws the profile's header, cards and app tiles into img/.

Run: python3 cards.py   (needs pycairo, Pillow and the P052 font)
Icons and screenshots come from each project's own repository.
"""
import base64, io, pathlib, urllib.request
from html import escape

import cairo
from PIL import Image

OUT = pathlib.Path(__file__).parent / "img"
RAW = "https://raw.githubusercontent.com/zakijss/"
SANS = "-apple-system, BlinkMacSystemFont, 'Segoe UI', Helvetica, Arial, sans-serif"
THEMES = {
    "dark": dict(bg="#151b23", line="#3d444d", ink="#e6edf3", dim="#9198a1"),
    "light": dict(bg="#f6f8fa", line="#d1d9e0", ink="#1f2328", dim="#59636e"),
}
ARGENT, SABLE, GULES, VERT, OR = "#f2f2f2", "#2b2b2d", "#c62828", "#2e7d32", "#d9a441"

APPS = [
    ("MiniScale", "Tailscale, WireGuard"),
    ("MiniFin", "Jellyfin films, shows"),
    ("MiniTape", "Navidrome music"),
    ("MiniRack", "Live server stats"),
    ("MiniKey", "2FA codes"),
    ("MiniMart", "App store"),
    ("MiniTop", "Task manager"),
    ("MiniRadar", "Devices on your Wi-Fi"),
    ("MiniPulse", "Speed test"),
    ("MiniBook", "Onion OS docs"),
]
# name, title, line, picture, top of the 2:1 crop in the picture's pixels
PROJECTS = [
    ("armiger", "Armiger", "An open-world RPG grown from the arms you design", "Armiger/HEAD/docs/screens/joust.png", 150),
    ("endlesssky", "Endless Sky", "The space trading game, ported to the Miyoo", "EndlessSky/HEAD/miyoo/docs/menu.png", 0),
    ("supergameboy", "Super Game Boy++", "An Onion OS theme with logos that light up", "SuperGameBoy/HEAD/docs/main.png", 0),
    ("silsila", "Silsila", "Your raw DNA files, explored in a browser tab", "Silsila/HEAD/docs/banner.png", 0),
]


def fetch(path):
    with urllib.request.urlopen(RAW + path, timeout=60) as r:
        return r.read()


def uri(data, kind):
    return f"data:image/{kind};base64,{base64.b64encode(data).decode()}"


def crop(data, top, ratio, width):
    im = Image.open(io.BytesIO(data)).convert("RGB")
    im = im.crop((0, top, im.width, top + round(im.width / ratio)))
    if im.width > width:
        im = im.resize((width, round(width / ratio)), Image.LANCZOS)
    buf = io.BytesIO()
    im.save(buf, "WEBP", quality=88)
    return uri(buf.getvalue(), "webp")


def outline(text, size, spacing=0):
    """The text as SVG path data, starting at 0,0 on the baseline."""
    c = cairo.Context(cairo.RecordingSurface(cairo.CONTENT_ALPHA, None))
    c.select_font_face("P052", cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD)
    c.set_font_size(size)
    x = 0
    for ch in text:
        c.move_to(x, 0)
        c.text_path(ch)
        x += c.text_extents(ch).x_advance + spacing
    return "".join("MLCZ"[kind] + " ".join(f"{p:.1f}" for p in pts) for kind, pts in c.copy_path())


def star(x, y, r, colour):
    """A mullet of eight points voided, as in the arms: two squares, one turned 45 degrees."""
    from math import cos, pi, sin
    pts = " ".join(
        f"{x + q * sin(i * pi / 8):.1f},{y - q * cos(i * pi / 8):.1f}"
        for i in range(16) for q in [r if i % 2 == 0 else r * 0.765])
    return f'<polygon points="{pts}" fill="none" stroke="{colour}" stroke-width="{r * .24:.1f}"/>'


def header():
    merlons = "".join(f"V56H{x + 18}V66H{x + 36}" for x in range(0, 900, 36))
    stars = star(702, 29, 16, GULES) + star(768, 29, 16, SABLE) + star(834, 29, 16, VERT)
    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 900 240" width="900" height="240" role="img" aria-label="ZJSS">
<title>ZJSS</title>
<style>
  text {{ font: 25px {SANS}; fill: {ARGENT}; }}
  .arrow {{ animation: loose 1.1s cubic-bezier(.12, .8, .3, 1) .5s backwards; }}
  @keyframes loose {{ from {{ transform: translateX(-900px); }} }}
  @media (prefers-reduced-motion: reduce) {{ .arrow {{ animation: none; }} }}
</style>
<clipPath id="c"><rect width="900" height="240" rx="12"/></clipPath>
<g clip-path="url(#c)">
<rect width="900" height="240" fill="{ARGENT}"/>
{stars}
<path d="M0 66{merlons}V214H0Z" fill="{SABLE}"/>
<rect y="214" width="900" height="26" fill="{GULES}"/>
<path transform="translate(44 163)" d="{outline("ZJSS", 104, 6)}" fill="{ARGENT}"/>
<text x="352" y="121">Security labs and self-hosted servers.</text>
<text x="352" y="158">Apps, games and themes for the Miyoo.</text>
<g class="arrow"><path d="M48 195H838" stroke="{OR}" stroke-width="2.5"/><path d="M854 195l-22 -6.500 5 6.500 -5 6.500zM46 195l-8 -7h16l8 7 -8 7h-16z" fill="{OR}"/></g>
</g>
<rect x=".5" y=".5" width="899" height="239" rx="11.500" fill="none" stroke="#808080" stroke-opacity=".45"/>
</svg>
'''


def card(w, h, t, label, pic, pic_h, title="", line=""):
    """A picture in a frame, with a caption under it when h leaves room for one."""
    caption = title and f'''<text class="n" x="16" y="{pic_h + 29}">{escape(title)}</text>
<text class="d" x="16" y="{pic_h + 51}">{escape(line)}</text>
'''
    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" role="img" aria-label="{escape(label)}">
<style>.n {{ font: 600 17px {SANS}; fill: {t["ink"]}; }} .d {{ font: 14px {SANS}; fill: {t["dim"]}; }}</style>
<clipPath id="c"><rect width="{w}" height="{h}" rx="10"/></clipPath>
<g clip-path="url(#c)"><rect width="{w}" height="{h}" fill="{t["bg"]}"/>
<image href="{pic}" width="{w}" height="{pic_h}" preserveAspectRatio="xMidYMid slice"/></g>
{caption}<rect x=".5" y=".5" width="{w - 1}" height="{h - 1}" rx="9.500" fill="none" stroke="{t["line"]}"/>
</svg>
'''


def tile(t, name, line, icon):
    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 164 146" width="164" height="146" role="img" aria-label="{escape(name)}: {escape(line)}">
<style>text {{ text-anchor: middle; }} .n {{ font: 600 15px {SANS}; fill: {t["ink"]}; }} .d {{ font: 12.5px {SANS}; fill: {t["dim"]}; }}</style>
<rect x=".5" y=".5" width="163" height="145" rx="9.500" fill="{t["bg"]}" stroke="{t["line"]}"/>
<image href="{icon}" x="45" y="13" width="74" height="74"/>
<text class="n" x="82" y="109">{name}</text>
<text class="d" x="82" y="129">{line}</text>
</svg>
'''


def main():
    OUT.mkdir(exist_ok=True)
    (OUT / "header.svg").write_text(header())
    deck = crop(fetch("MiniDeck/HEAD/docs/hero.jpg"), 90, 2, 1672)
    icons = {name: uri(fetch(f"{name}/HEAD/app/icon.png"), "png") for name, _ in APPS}
    pics = {p[0]: crop(fetch(p[3]), p[4], 2, 832) for p in PROJECTS}
    for theme, t in THEMES.items():
        (OUT / f"minideck-{theme}.svg").write_text(card(836, 418, t, "MiniDeck", deck, 418))
        for name, line in APPS:
            (OUT / f"{name.lower()}-{theme}.svg").write_text(tile(t, name, line, icons[name]))
        for key, title, line, _, _ in PROJECTS:
            (OUT / f"{key}-{theme}.svg").write_text(card(416, 276, t, f"{title}: {line}", pics[key], 208, title, line))


if __name__ == "__main__":
    main()
