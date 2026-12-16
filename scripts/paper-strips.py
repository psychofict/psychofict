#!/usr/bin/env python3
"""Draw the README's paper previews (assets/papers/) from the portfolio's own research figures.

  python3 scripts/paper-strips.py [PORTFOLIO] [GENERATOR]

Every paper gets the same strip, 1600 x 400: the portfolio figure's two sides next to each
other, with the same tags. The four segmentation papers show a Cityscapes photo and the model's
labels for each pixel (pictures/research/<id>-in.webp and -out.webp, cropped from the papers'
own figures). IAAI-27 is a time-series paper, so its strip is the portfolio's drawn schematic
(schem.py in the generator): the meter's readings and the detector's score, in a light and a
dark version for GitHub's two themes.

The script writes an HTML page and shoots each strip in a headless browser (agent-browser),
because the tags use the portfolio's typeface, Geist Mono, from Google Fonts.
"""

import pathlib
import subprocess
import sys
import tempfile

ROOT = pathlib.Path(__file__).resolve().parent.parent
OUT = ROOT / "assets" / "papers"
HOME = pathlib.Path.home()
PORTFOLIO = pathlib.Path(sys.argv[1]) if len(sys.argv) > 1 else HOME / "Downloads/psychofict.github.io"
GENERATOR = pathlib.Path(sys.argv[2]) if len(sys.argv) > 2 else HOME / "Downloads/portfolio-mockups-2026-12-15/build/site"
sys.path.insert(0, str(GENERATOR))
from schem import SCHEM_IN, SCHEM_OUT  # noqa: E402

PHOTOS = [("cw-bass", "CW-BASS"), ("farcluss", "FARCLUSS"), ("cw-bass-v2", "CW-BASS v2"), ("pixcon", "PixCon")]
# The portfolio's two themes (stylesheet.css :root and [data-theme="dark"]).
THEMES = {
    "light": "--paper:#ECEDEF;--paper-2:#E1E3EA;--ink:#0F1E8A;--ink-3:#56608F;--line-strong:rgba(15,30,138,.3);--lime:#C4F23A;--on-lime:#0F1E8A",
    "dark": "--paper:#081340;--paper-2:#0E1B55;--ink:#E8EBF7;--ink-3:#939CC6;--line-strong:rgba(232,235,247,.28);--lime:#C4F23A;--on-lime:#0F1E8A",
}

CSS = """
body { margin: 0; padding: 20px; background: #fff; font-family: 'Geist Mono', monospace; }
.strip { position: relative; display: grid; grid-template-columns: 1fr 1fr; width: 1600px; height: 400px; margin-bottom: 20px;
  background: var(--paper-2); outline: 2px solid var(--line-strong); outline-offset: -2px; overflow: hidden; }
.half { position: relative; overflow: hidden; }
.half img, .half svg { display: block; width: 800px; height: 400px; object-fit: cover; }
.bar { position: absolute; left: 796px; top: 0; bottom: 0; width: 8px; background: var(--lime);
  border-left: 2px solid var(--on-lime); border-right: 2px solid var(--on-lime); box-sizing: border-box; }
.tag { position: absolute; top: 20px; left: 20px; padding: 10px 14px; font: 500 20px/1 'Geist Mono', monospace;
  letter-spacing: .1em; text-transform: uppercase; background: var(--paper); color: var(--ink); }
.tag.out { background: var(--on-lime); color: var(--lime); }
[data-theme=dark] .tag.out { background: var(--lime); color: #0F1E8A; }
.s-bg { fill: var(--paper-2); }
.s-ref { fill: var(--paper); stroke: var(--line-strong); }
.s-ref-shift, .s-key { fill: var(--lime); stroke: var(--on-lime); stroke-width: 1; }
.s-series { fill: none; stroke: var(--ink); stroke-width: 2.4; stroke-linejoin: round; }
.s-mark { stroke: var(--ink-3); stroke-width: 1.2; }
.s-alert { stroke: var(--ink); stroke-width: 1.6; }
.s-t { font: 500 27px 'Geist Mono', monospace; letter-spacing: .06em; text-transform: uppercase; fill: var(--ink); }
"""


def strip(sid, theme, left, right, tag_in, tag_out):
    return (f'<div class="strip" id="{sid}" data-theme="{theme}" style="{THEMES[theme]}">'
            f'<div class="half">{left}<span class="tag">{tag_in}</span></div>'
            f'<div class="half">{right}<span class="tag out">{tag_out}</span></div><span class="bar"></span></div>')


def page():
    rows = []
    for pid, model in PHOTOS:
        pic = lambda side: f'<img src="file://{PORTFOLIO}/pictures/research/{pid}-{side}.webp" alt="">'  # noqa: E731
        rows.append(strip(pid, "light", pic("in"), pic("out"), "Input", model))
    for theme in THEMES:
        rows.append(strip(f"iaai-{theme}", theme, SCHEM_IN, SCHEM_OUT, "Readings", "Detector"))
    return ('<!doctype html><html><head><meta charset="utf-8">'
            '<link href="https://fonts.googleapis.com/css2?family=Geist+Mono:wght@500&display=swap" rel="stylesheet">'
            f'<style>{CSS}</style></head><body>{"".join(rows)}</body></html>')


def shoot(html):
    ab = ["agent-browser", "--session", "paper-strips"]
    run = lambda *a: subprocess.run(ab + list(a), check=True, capture_output=True)  # noqa: E731
    run("open", f"file://{html}")
    run("set", "viewport", "1700", "1000")
    run("reload")
    run("wait", "2500")
    OUT.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory() as d:
        for pid, _ in PHOTOS:
            png = pathlib.Path(d) / f"{pid}.png"
            run("screenshot", f"#{pid}", str(png))
            # Photos compress far better as JPEG; the drawn strips stay PNG.
            subprocess.run(["convert", str(png), "-strip", "-quality", "84", str(OUT / f"{pid}.jpg")], check=True)
        for theme in THEMES:
            png = pathlib.Path(d) / f"iaai-{theme}.png"
            run("screenshot", f"#iaai-{theme}", str(png))
            subprocess.run(["convert", str(png), "-strip", "-define", "png:compression-level=9", str(OUT / f"iaai-{theme}.png")], check=True)
    run("close")


if __name__ == "__main__":
    with tempfile.TemporaryDirectory() as d:
        html = pathlib.Path(d) / "strips.html"
        html.write_text(page(), encoding="utf-8")
        shoot(html)
    print("drew", ", ".join(p.name for p in sorted(OUT.iterdir())))
