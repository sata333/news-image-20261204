# The World in One Page — Friday 4 December 2026

[![make.fun · news-image-20261204](https://make.fun/badge/news-image-20261204.svg)](https://make.fun/bounty/news-image-20261204?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261204)
[![rank](https://make.fun/badge/news-image-20261204/sata333/news-image-20261204/rank.svg)](https://make.fun/bounty/news-image-20261204/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261204)
[![reward](https://make.fun/badge/news-image-20261204/sata333/news-image-20261204/reward.svg)](https://make.fun/bounty/news-image-20261204?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261204)

**37 stories** from one full day of world news — Friday 4 December 2026,
00:00–23:59 UTC — summed up in a single 1024×1024 image.

## Top stories

1. **US jobs shock sinks Wall Street** — November payrolls fall 6,000 against
   +90,000 expected; the S&P 500 drops 1.47% and the Nasdaq 2.59%.
2. **Blast kills 5 at Russia's Sarov nuclear arms centre** — a gunpowder
   charge detonates at a conventional-munitions shop; officials say no
   radiation leaked.
3. **Papua riots death toll reaches 62** — police report 62 killed, 69 hurt
   and 11,000 evacuated after unrest sparked by an attack on a Papuan
   students' residence.

## Layout

A one-page newspaper: masthead with the full date, a hero band, a world map
with the day's datelines marked, a UTC timeline of the key moments, twelve
illustrated top-story cards, and "The Day in Brief" lists across nine
region/field sections (North America, Latin America, Europe West, Europe
East & Ukraine, Middle East, Africa, Asia & Pacific, Markets & Business,
Tech, Science & Sport). Contested or unverified claims are marked `*`
(CLAIMED / UNVERIFIED). All times are UTC.

## Sources

AP, Reuters, Bloomberg, SCMP, Al Jazeera, Times of Israel, Nikkei Asia,
Techmeme, Barchart, DropSite News, OneTurn, Vocemundi, Tearfund/ReliefWeb,
Open Chronicle, Philstar, Inquirer, SportsCafe, ISL. Every story carries the
UTC time of its first report on 4 December 2026, and the program asserts
all of them fall inside that UTC day.

## How to run

Python 3 standard library only — no third-party packages, no network, no
system fonts (text uses a 5×7 bitmap font defined in the code).

```sh
python3 main.py
# writes output/entry.png (1024x1024, deterministic: two runs are
# byte-identical). Set MAKEFUN_OUTPUT_DIR to choose another output dir.
```

## Files

- `main.py` — the whole generator (research data, layout, PNG encoder)
- `output/entry.png` — the finished page
- `worldmap.txt` — land bitmap used for the small world map
- `README.md`, `LICENSE` — this file and the MIT licence
