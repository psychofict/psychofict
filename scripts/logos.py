#!/usr/bin/env python3
"""Build the profile's logo tiles (assets/logos/*.png, 128 px) from the portfolio's files.

  python3 scripts/logos.py [PORTFOLIO] [GENERATOR]

PORTFOLIO is the psychofict.github.io checkout (default ~/Downloads/psychofict.github.io), whose
pictures/logos/ holds each project's own logo at 128 px. GENERATOR is the portfolio generator
folder (default ~/Downloads/portfolio-mockups-2026-12-15/build/site), whose logos-src.json and
aaai-mark.svg hold the third-party marks. The usage widget's icon is its own repository's
assets/icon-256.png, fetched to SCRATCH (below) before a run.

Three treatments, so every logo reads on GitHub's light and dark themes:
  fill  an app icon that fills its tile: rounded corners only
  tile  a symbol on a white rounded tile with a hairline border
  dark  a symbol on a dark tile (React's mark, which is pale cyan)
Third-party marks keep their real colours.
"""

import json
import pathlib
import re
import subprocess
import sys
import tempfile

from PIL import Image, ImageDraw

ROOT = pathlib.Path(__file__).resolve().parent.parent
OUT = ROOT / "assets" / "logos"
HOME = pathlib.Path.home()
PORTFOLIO = pathlib.Path(sys.argv[1]) if len(sys.argv) > 1 else HOME / "Downloads/psychofict.github.io"
GENERATOR = pathlib.Path(sys.argv[2]) if len(sys.argv) > 2 else HOME / "Downloads/portfolio-mockups-2026-12-15/build/site"
SCRATCH = pathlib.Path(tempfile.gettempdir()) / "psychofict-logo-src"

SIZE, RADIUS, PAD, BORDER = 128, 28, 18, (208, 215, 222, 255)  # GitHub's border grey

# name: (source, treatment). A source is a portfolio logo, "mark:<slug>" from logos-src.json,
# or a path.
LOGOS = {
    # open source
    "tillbench": ("tillbench", "tile"),
    "hwpkit": ("hwpkit", "tile"),
    "claude-usage-widget": (str(SCRATCH / "icon-256.png"), "fill"),
    "claudehop": ("claudehop", "fill"),
    "codexwatch": ("codexwatch", "fill"),
    "codexhop": ("codexhop", "fill"),
    "tzohar-engine": ("tzohar-engine", "tile"),
    "phila-connector": ("phila-connector", "tile"),
    "chingu-care-ai-fire-tv": ("chingu-care-ai-fire-tv", "fill"),
    "imali-ai-feature-phone": ("imali-ai-feature-phone", "tile"),
    "tv-care-kit": ("mark:react", "dark"),
    "onhours": ("onhours", "fill"),
    # experience
    "ebenworks": ("ebenworks", "tile"),
    "gractor": ("gractor", "tile"),
    "korea-university": ("korea-university", "tile"),
    "glit": ("glit", "tile"),
    # venues and the papers' code
    "ieee": ("mark:ieee", "tile"),
    "elsevier": (str(PORTFOLIO / "pictures/elsevier-mark.webp"), "tile"),
    "arxiv": ("mark:arxiv", "tile"),
    "aaai": ("mark:aaai", "tile"),
    "pytorch": ("mark:pytorch", "tile"),
}


def _mask(size, radius):
    m = Image.new("L", (size, size), 0)
    ImageDraw.Draw(m).rounded_rectangle((0, 0, size - 1, size - 1), radius, fill=255)
    return m


NUMBER = re.compile(r"[-+]?(?:\d+\.?\d*|\.\d+)(?:[eE][-+]?\d+)?")


def _spaced(d):
    """Rewrite path data with every token spaced out. ImageMagick's SVG reader misreads compact
    numbers ("1.5.5", "2-1") and arc flags written together ("a9 9 0 000 14" is flags 0, 0, x 0)."""
    out, i, cmd, n = [], 0, "", 0
    while i < len(d):
        c = d[i]
        if c in " ,\t\n":
            i += 1
        elif c.isalpha():
            out.append(c)
            cmd, n, i = c, 0, i + 1
        elif cmd in "aA" and n % 7 in (3, 4):  # the large-arc and sweep flags are one digit each
            out.append(c)
            n, i = n + 1, i + 1
        else:
            m = NUMBER.match(d, i)
            out.append(m.group(0))
            n, i = n + 1, m.end()
    return " ".join(out)


def _mark(slug):
    """Render one SVG mark to a transparent 256 px image with ImageMagick."""
    if slug == "aaai":
        svg = (GENERATOR / "aaai-mark.svg").read_text(encoding="utf-8")
        # The portfolio themes this mark through CSS variables; keep each one's fallback colour.
        svg = re.sub(r"var\(--[\w-]+,\s*(#[0-9a-fA-F]{3,8})\)", r"\1", svg)
    else:
        m = json.loads((GENERATOR / "logos-src.json").read_text(encoding="utf-8"))[slug]
        body = re.sub(r'd="([^"]+)"', lambda d: f'd="{_spaced(d.group(1))}"', m["body"])
        svg = (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="{m["viewBox"]}" '
               f'fill="#{m["hex"]}">{body}</svg>')
    with tempfile.TemporaryDirectory() as d:
        src, dst = pathlib.Path(d) / "m.svg", pathlib.Path(d) / "m.png"
        src.write_text(svg, encoding="utf-8")
        subprocess.run(["convert", "-background", "none", "-density", "1200", str(src),
                        "-resize", "256x256", str(dst)], check=True)
        return Image.open(dst).convert("RGBA")


def _load(source):
    if source.startswith("mark:"):
        return _mark(source[5:])
    path = pathlib.Path(source)
    if not path.is_absolute():
        path = PORTFOLIO / "pictures/logos" / f"{source}.webp"
    return Image.open(path).convert("RGBA")


def _fit(img, box):
    img = img.crop(img.getbbox() or (0, 0, *img.size))
    scale = box / max(img.size)
    return img.resize((max(1, round(img.width * scale)), max(1, round(img.height * scale))), Image.LANCZOS)


def build(source, treatment):
    img = _load(source)
    if treatment == "fill":
        tile = img.resize((SIZE, SIZE), Image.LANCZOS)
        tile.putalpha(Image.composite(tile.getchannel("A"), Image.new("L", tile.size, 0), _mask(SIZE, RADIUS)))
        return tile
    ground = (32, 35, 42, 255) if treatment == "dark" else (255, 255, 255, 255)
    tile = Image.new("RGBA", (SIZE, SIZE), (0, 0, 0, 0))
    draw = ImageDraw.Draw(tile)
    draw.rounded_rectangle((0, 0, SIZE - 1, SIZE - 1), RADIUS, fill=BORDER if treatment == "tile" else ground)
    draw.rounded_rectangle((2, 2, SIZE - 3, SIZE - 3), RADIUS - 2, fill=ground)
    mark = _fit(img, SIZE - 2 * PAD)
    tile.alpha_composite(mark, ((SIZE - mark.width) // 2, (SIZE - mark.height) // 2))
    return tile


if __name__ == "__main__":
    OUT.mkdir(parents=True, exist_ok=True)
    for name, (source, treatment) in LOGOS.items():
        build(source, treatment).save(OUT / f"{name}.png", optimize=True)
    print(f"drew {len(LOGOS)} logos into {OUT.relative_to(ROOT)}/")
