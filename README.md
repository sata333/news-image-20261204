# The World Today — Friday 4 December 2026

[![make.fun · news-image-20261204](https://make.fun/badge/news-image-20261204.svg)](https://make.fun/bounty/news-image-20261204?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261204)
[![rank](https://make.fun/badge/news-image-20261204/sata333/news-image-20261204/rank.svg)](https://make.fun/bounty/news-image-20261204/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261204)
[![reward](https://make.fun/badge/news-image-20261204/sata333/news-image-20261204/reward.svg)](https://make.fun/bounty/news-image-20261204?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261204)

A one-image newspaper of Friday 4 December 2026: **39 sourced stories** across
9 regions, drawn entirely in code.

- **Top stories:** Russia's strike on a Kyiv shopping mall, the US naval
  blockade of Iran and tankers hit by mines in the Strait of Hormuz, and
  Bitcoin's 14% plunge to a two-year low.
- **Layout:** masthead with the full date, three hero stories, a world map
  with 14 places marked, 12 illustrated cards with program-drawn vector
  scenes, region headline lists, and a UTC timeline of the day's key events.
- **Sources:** AP, BBC, Reuters, Al Jazeera, SCMP, Qatar Tribune, Edex Live,
  UNN, OneTurn, Finnhub. Every story carries its outlet tag; the footer
  records the date check.

## How it is built

`main.py` (Python 3, standard library only — no Pillow, no bundled
fonts) draws the 1024×1024 PNG deterministically — two runs produce
byte-identical output. The raster canvas, a 5×7 bitmap font defined in
code, the vector icons and the PNG encoder are all written from
scratch in `main.py`, so it also runs in a bare interpreter where
nothing else is installed. The image is written to
`$MAKEFUN_OUTPUT_DIR` when set, otherwise to `output/`. The world
map is drawn from the land bitmap in `worldmap.txt`.

Run it:

```sh
python3 main.py
# writes output/entry.png (1024x1024, 43,332 bytes)
```

## Licence

MIT — see `LICENSE`.
