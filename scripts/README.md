# Profile maintenance runbook

## Cards (at a glance, Claude Code usage)

```bash
python3 scripts/refresh-stats.py   # Claude Code card; then commit README.md and assets/
python3 scripts/cards.py           # "at a glance" card, after editing GLANCE in cards.py
```

`refresh-stats.py` reads `~/.config/claude-token-tracker/history.db` (the
claude-token-tracker widget's accumulated store), leaves out the claude-mem plugin's
`observer-sessions`, redraws `assets/claude-usage-{light,dark}.svg` and rewrites the
`<!-- CLAUDE-STATS:START/END -->` block in README.md. It replaces the whole block, so it
always converges to current data. Never edit those numbers by hand.

The cards use the portfolio's print style: paper ground, navy ink, one lime tile, numbers in
Big Shoulders Display and labels in Geist, all embedded from `scripts/fonts/` (SIL Open Font
License, `OFL-*.txt`). `cards.py` measures each number with the font's own metrics and sizes
it to fit its tile; every label is drawn at 20px or more so it reads at about 11px on a phone.
The README links the cards by their raw.githubusercontent.com URL with a `?v=` suffix taken
from the drawing, so a redraw gets a fresh URL past GitHub's image cache. GitHub wraps README
images in links, so a `<picture>` switches on theme only; a source keyed on screen width is
ignored. That is why each card has one 640px design per theme.

## Paper previews

```bash
python3 scripts/paper-strips.py   # assets/papers/, from the portfolio's research figures
```

Every paper has the same 1600x400 strip, the portfolio figure's two sides next to each other
with the same tags: a Cityscapes photo and the model's labels for the four segmentation papers
(`pictures/research/<id>-in.webp` and `-out.webp`), and the drawn schematic for IAAI-27 (the
generator's `schem.py`), light and dark. Change a figure on the portfolio first, then run this.
The script shoots the strips in a headless browser (agent-browser).

## Logos

```bash
python3 scripts/logos.py   # assets/logos/*.png, 128 px, from the portfolio's pictures/logos/
```

Every project, role and venue logo in the README is a 128 px PNG drawn by `scripts/logos.py`
from the portfolio checkout (`~/Downloads/psychofict.github.io/pictures/logos/`) and the
portfolio generator's marks (`logos-src.json`, `aaai-mark.svg`). An app icon keeps its own
tile with rounded corners; a plain symbol goes on a white rounded tile with a hairline border,
so dark symbols still read on GitHub's dark theme. Add a project to the portfolio first, then
to `LOGOS` in the script. The usage widget's icon is its repository's `assets/icon-256.png`;
the script's docstring says where to put it before a run.

## Stats / streak cards

The README embeds two self-hosted card services (Vercel account `psychofict`):

| Card | Vercel project | URL | Token env var |
|------|----------------|-----|---------------|
| GitHub stats + top languages | `grs` | grs-iota.vercel.app | `PAT_1` |
| Streak | `streak` | streak-kappa.vercel.app | `TOKEN` |

**If a card shows "Something went wrong"**, its GitHub token has died. Both died
2026-08-06 when a 30-day PAT expired — and the endpoints still returned HTTP 200 +
`image/svg+xml`, so check the SVG *text*, not the status code.

Fix (per project):

```bash
vercel link --project grs        # or streak
vercel env rm PAT_1 production   # TOKEN for streak
vercel env add PAT_1 production  # paste a classic PAT, scopes: repo + read:user, no expiry
vercel redeploy https://grs-iota.vercel.app
```

As of 2026-08-07 both hold the gh CLI's OAuth token as a stopgap — `gh auth logout`
will kill the cards until a dedicated PAT is swapped in.

## Contribution snake

`.github/workflows/snake.yml` runs daily and pushes to the `output` branch. If the
snake image breaks, check the Actions tab first.

## Pinned repos

No public API. Reorder via the profile page ("Customize your pins" + move buttons).
The reorder POSTs are async and can race — after reordering, verify twice a minute
apart:

```bash
gh api graphql -f query='{ user(login: "psychofict") { pinnedItems(first: 6, types: REPOSITORY) { nodes { ... on Repository { nameWithOwner } } } } }' --jq '[.data.user.pinnedItems.nodes[].nameWithOwner]'
```

Intended order (Eben, 16 Dec 2026): CW-BASS, FARCLUSS, CW-BASS-v2, PixCon, hwpkit,
StaticB1/claude_ai_usage_widget. The papers' code comes first, as on the portfolio; tillbench
stays first among the README's tools but is off the pins (six slots, seven candidates).

## Facts that age

The HTML comment at the top of README.md lists every claim that can go stale (paper
statuses, leaderboard ranks, platform counts) and where to verify each. Sweep it when
anything ships or publishes.
