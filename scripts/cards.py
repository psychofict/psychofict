#!/usr/bin/env python3
"""Draw the profile's SVG cards (light and dark) into assets/.

The cards use the portfolio's print style (psychofict.github.io): paper ground, navy ink, one
lime tile, numbers in Big Shoulders Display, labels in Geist, small captions in Geist Mono.
The fonts (SIL Open Font License, scripts/fonts/OFL-*.txt) are embedded in each SVG, because
an SVG shown as an image cannot load a web font.

  python3 scripts/cards.py          # redraws the "at a glance" card
  python3 scripts/refresh-stats.py  # redraws the Claude Code card (imports this module)

The README shows each card at 640px through <picture>, with a dark source for GitHub's dark
theme. GitHub wraps README images in links, so only the theme switch works; a source keyed
on screen width would be ignored. A phone shows a card at about 358px, so every label is drawn
at 20px or more and comes out at 11px or more there.
"""

import base64
import pathlib
from html import escape

from fontTools.ttLib import TTFont

ROOT = pathlib.Path(__file__).resolve().parent.parent
ASSETS = ROOT / "assets"
FONTS = pathlib.Path(__file__).resolve().parent / "fonts"

# The portfolio's two themes (stylesheet.css :root and [data-theme="dark"]).
THEMES = {
    "light": dict(ground="#ECEDEF", ink="#0F1E8A", ink2="#3A4682", ink3="#56608F", rule="#0F1E8A"),
    "dark": dict(ground="#081340", ink="#E8EBF7", ink2="#BAC1DF", ink3="#939CC6", rule="#E8EBF7"),
}
LIME, ON_LIME = "#C4F23A", "#0F1E8A"
RULE_OPACITY = 0.28

DISPLAY, SANS, MONO = "BigShouldersDisplay-800.woff2", "Geist-500.woff2", "GeistMono-500.woff2"
FAMILY = {DISPLAY: "'BSD', 'Arial Narrow', sans-serif", SANS: "'Geist', -apple-system, 'Segoe UI', sans-serif",
          MONO: "'GeistMono', ui-monospace, Menlo, monospace"}
_metrics = {}


def text_width(text: str, font: str, size: float, tracking: float = 0) -> float:
    """Advance width of `text` in px from the font's own metrics (kerning ignored)."""
    if font not in _metrics:
        f = TTFont(FONTS / font)
        _metrics[font] = (f.getBestCmap(), f["hmtx"], f["head"].unitsPerEm)
    cmap, hmtx, upm = _metrics[font]
    units = sum(hmtx[cmap.get(ord(c), cmap[32])][0] for c in text)
    return units * size / upm + tracking * size * len(text)


def fit(texts, font: str, width: float, largest: float) -> float:
    """The largest size up to `largest` at which every text fits `width`."""
    return min([largest] + [largest * width / text_width(t, font, largest) for t in texts])


def _font_css() -> str:
    faces = []
    for name, file in (("BSD", DISPLAY), ("Geist", SANS), ("GeistMono", MONO)):
        data = base64.b64encode((FONTS / file).read_bytes()).decode()
        faces.append(f"@font-face{{font-family:'{name}';src:url(data:font/woff2;base64,{data}) format('woff2');}}")
    return "".join(faces)


def _svg(width: int, height: int, theme: str, title: str, body: str) -> str:
    t = THEMES[theme]
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" '
        f'viewBox="0 0 {width} {height}" role="img" aria-label="{escape(title)}">'
        f"<title>{escape(title)}</title>"
        f"<style>{_font_css()}"
        f".d{{font-family:{FAMILY[DISPLAY]};}}.s{{font-family:{FAMILY[SANS]};}}"
        f".m{{font-family:{FAMILY[MONO]};letter-spacing:0.1em;}}</style>"
        f'<rect width="{width}" height="{height}" fill="{t["ground"]}"/>'
        f"{body}"
        f'<rect x="0.75" y="0.75" width="{width - 1.5}" height="{height - 1.5}" fill="none" '
        f'stroke="{t["rule"]}" stroke-opacity="{RULE_OPACITY}" stroke-width="1.5"/></svg>'
    )


def _text(x, y, cls, size, s, fill, anchor="start") -> str:
    return (f'<text x="{x:.1f}" y="{y:.1f}" class="{cls}" font-size="{size:.1f}" fill="{fill}" '
            f'text-anchor="{anchor}">{escape(s)}</text>')


def _rule(theme, x1, y1, x2, y2) -> str:
    t = THEMES[theme]
    return (f'<line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" stroke="{t["rule"]}" '
            f'stroke-opacity="{RULE_OPACITY}" stroke-width="1"/>')


def write(name: str, svgs: dict) -> None:
    ASSETS.mkdir(exist_ok=True)
    for variant, svg in svgs.items():
        (ASSETS / f"{name}-{variant}.svg").write_text(svg, encoding="utf-8")


# ---------------------------------------------------------------- at a glance

GLANCE = [  # the portfolio's six results, in its order (psychofict.github.io, "Impact and results")
    ("5", ["first-author papers,", "three peer-reviewed"]),
    ("120", ["TillBench tasks", "70 public, 50 private"]),
    ("Nightly", ["anomaly detection", "in production"]),
    ("16", ["open-source", "repositories"]),
    ("50,000+", ["PyPI downloads", "4 packages, Jun–Dec 2026"]),
    ("2", ["reviewer for CVPR", "and Neural Networks"]),
]
GLANCE_TITLE = ("At a glance: 5 first-author papers, three peer-reviewed; 120 TillBench tasks (70 public and 50 private); anomaly detection in production every night; 16 open-source "
                "repositories; 50,000+ PyPI downloads across four packages from June to December 2026; peer reviewer for CVPR "
                "and Neural Networks")


def glance_cards() -> dict:
    """Two columns, three rows; the first tile is lime, as on the portfolio's results board."""
    W, CW, CH, PAD = 640, 320, 156, 26
    size = fit([f for f, _ in GLANCE], DISPLAY, CW - 2 * PAD, 84)
    svgs = {}
    for theme in THEMES:
        t = THEMES[theme]
        body = [f'<rect x="0" y="0" width="{CW}" height="{CH}" fill="{LIME}"/>']
        for i, (fig, label) in enumerate(GLANCE):
            col, row = i % 2, i // 2
            x, y = col * CW, row * CH
            ink, ink2 = (ON_LIME, ON_LIME) if i == 0 else (t["ink"], t["ink2"])
            if col:
                body.append(_rule(theme, x, y, x, y + CH))
            if row:
                body.append(_rule(theme, x, y, x + CW, y))
            body.append(_text(x + PAD, y + 22 + size * 0.74, "d", size, fig.upper(), ink))
            for j, line in enumerate(label):
                body.append(_text(x + PAD, y + 22 + size * 0.74 + 30 + j * 26, "s", 21, line, ink2))
        svgs[theme] = _svg(W, 3 * CH, theme, GLANCE_TITLE, "".join(body))
    return svgs


# ---------------------------------------------------------------- Claude Code usage

def usage_cards(processed: str, stats: list, since: str, snapshot: str) -> dict:
    """processed: e.g. "325.6B"; stats: four (value, label) pairs; since/snapshot: "May 2026".

    A lime band with the total, then the four figures two by two.
    """
    title = (f"Claude Code usage from local telemetry, {since} to {snapshot}: {processed} tokens "
             "processed, " + ", ".join(f"{label} {value}" for value, label in stats))
    W, BAND, CH, PAD = 640, 176, 112, 26
    H = BAND + 2 * CH
    big = fit([processed.upper()], DISPLAY, 330, 118)
    big_w = text_width(processed.upper(), DISPLAY, big)
    small = fit([v.upper() for v, _ in stats], DISPLAY, W / 2 - 2 * PAD, 48)
    svgs = {}
    for theme in THEMES:
        t = THEMES[theme]
        body = [f'<rect x="0" y="0" width="{W}" height="{BAND}" fill="{LIME}"/>',
                f'<rect x="{PAD}" y="{PAD - 1}" width="13" height="13" fill="{ON_LIME}"/>',
                _text(PAD + 22, PAD + 11, "m", 16, "CLAUDE CODE", ON_LIME),
                _text(W - PAD, PAD + 11, "m", 15, f"{since} – {snapshot}".upper(), ON_LIME, "end"),
                _text(PAD - 2, BAND - 30, "d", big, processed.upper(), ON_LIME),
                _text(PAD + big_w + 16, BAND - 30, "s", 22, "tokens processed", ON_LIME)]
        for i, (value, label) in enumerate(stats):
            col, row = i % 2, i // 2
            x, y = col * W / 2, BAND + row * CH
            if col:
                body.append(_rule(theme, x, y, x, y + CH))
            if row:
                body.append(_rule(theme, x, y, x + W / 2, y))
            body.append(_text(x + PAD, y + 22 + small * 0.74, "d", small, value.upper(), t["ink"]))
            body.append(_text(x + PAD, y + 22 + small * 0.74 + 32, "s", 20, label, t["ink2"]))
        svgs[theme] = _svg(W, H, theme, title, "".join(body))
    return svgs


if __name__ == "__main__":
    write("glance", glance_cards())
    print("drew assets/glance-*.svg")
