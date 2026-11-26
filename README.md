# The World in One Day — 25 November 2026

[![news-image-20261125](https://make.fun/badge/news-image-20261125.svg)](https://make.fun/bounty/news-image-20261125)
[![rank](https://make.fun/badge/news-image-20261125/dillahhhh/news-image-20261125-v3/rank.svg)](https://make.fun/bounty/news-image-20261125)
[![reward](https://make.fun/badge/news-image-20261125/dillahhhh/news-image-20261125-v3/reward.svg)](https://make.fun/bounty/news-image-20261125)

A one-page newspaper front page that sums up the world's news on
**Wednesday, 25 November 2026** in a single image: 38 verified stories
from 7 regions, led by six illustrated front-page stories, a full
list of the day's main stories, a short "also today" column, and a
world map with a numbered pin for every story.

## What happened that day

- **China launches its first foreign astronaut** — Pakistan's
  Zeeshan Ali boards Tiangong aboard Shenzhou-24.
- **At least 31 killed in a Cairo tanker fire** — a fuel tanker
  overturns and burns in Al Warraq, Giza, destroying 27 vehicles.
- **Houthis claim a hit on the Ras Tanura refinery** in Saudi Arabia
  (reported as a claim, not a confirmed strike).
- **Merz: Russia wants more than Ukraine** — the German chancellor
  warns of escalation and defends defence spending and Ukraine aid.
- **All hostages freed in a Cartagena siege** — police storm a
  supermarket in Colombia; one captor killed, all survivors safe.
- **World logs six days above +2°C** — the first six-day streak
  2°C above pre-industrial, peaking at 2.24°C.
- Plus: US tariff proposals on 14 economies, the Huawei verdict in
  New York, a Senate probe of Nvidia's Huang, judges urging
  the Netanyahu case be dropped, Poland's planned border no-fly zone,
  Ukrainian drones hitting two Russian refineries, 19 killed by RSF
  drones in Sudan's Blue Nile, a 36% garment pay rise in Dhaka,
  an Australia–Solomon Islands treaty, a sharp Asian market sell-off,
  Ukraine hitting five jets at Savasleyka airbase, a Boehly-led
  $10bn Lukoil deal, and twenty more stories — from a Eurostar
  strike and a postponed Macy's parade to a leaked Russian death toll.

A "DATE CHECK" strip at the foot of the page keeps four near-misses
out of the story: the Riyadh tower hit and the Dow crossing 50,000
both happened on 24 November, the Huawei verdict came late on
24 November (reported on the 25th), and the Shell–PDVSA deal was
signed on 24 November (announced on the 25th).

Every story was checked against at least two independent sources
before it made the page; the sources are listed in `stories.json`.

## Files

- `entry.png` — the finished 1024×1024 front page (the entry image).
- `render.py` — draws `entry.png` from `stories.json` with Pillow.
  Run `python3 render.py` to rebuild it, or `python3 render.py check`
  to also verify every map pin sits on land and write a 300 px
  thumbnail to `/tmp/entry-300.png`.
- `stories.json` — the 38 stories: headline, fact line, place,
  coordinates, region, tier, status, and verifying sources.
- `main.ts` — the entry point: copies `entry.png` to `/output`.

## Reproduce

```sh
python3 render.py check   # rebuilds entry.png, 0 warnings expected
```

The render is deterministic: running it twice produces the same bytes.
