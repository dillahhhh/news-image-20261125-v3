# The World in One Day — 25 November 2026

[![news-image-20261125](https://make.fun/badge/news-image-20261125.svg)](https://make.fun/bounty/news-image-20261125)
[![rank](https://make.fun/badge/news-image-20261125/dillahhhh/news-image-20261125-v3/rank.svg)](https://make.fun/bounty/news-image-20261125)
[![reward](https://make.fun/badge/news-image-20261125/dillahhhh/news-image-20261125-v3/reward.svg)](https://make.fun/bounty/news-image-20261125)

A one-page newspaper front page that sums up the world's news on
**Wednesday, 25 November 2026** in a single image: 20 verified stories
from 7 regions, led by three illustrated front-page stories, a full
list of the day's main stories, a short "also today" column, and a
world map with a numbered pin for every story.

## What happened that day

- **China launches its first foreign astronaut** — Pakistan's Muhammad
  Zeeshan Ali rides Shenzhou-24 to the space station and docks in
  3.5 hours.
- **At least 30 killed in a Cairo tanker fire** — a fuel tanker
  overturns and burns in Imbaba, destroying 27 vehicles.
- **Houthis claim a hit on the Ras Tanura refinery** in Saudi Arabia
  (reported as a claim, not a confirmed strike).
- Plus: US tariff proposals on 14 economies, the Huawei verdict in
  New York, Huang back at Nvidia under a Senate probe, judges urging
  the Netanyahu case be dropped, Poland's planned border no-fly zone,
  Ukrainian drones hitting two Russian refineries, 19 killed by RSF
  drones in Sudan's Blue Nile, a 36% garment pay rise in Bangladesh,
  an Australia–Solomon Islands treaty, a sharp Asian market sell-off,
  a breach hitting the CIA and the spy chief, and six more stories —
  from an Iraq court ruling to a leaked Russian death toll.

A "DATE CHECK" strip at the foot of the page keeps three near-misses
out of the story: the Riyadh tower hit and the Dow crossing 50,000
both happened on 24 November, and the Huawei verdict came late on
24 November (reported on the 25th).

Every story was checked against at least two independent sources
before it made the page; the sources are listed in `stories.json`.

## Files

- `entry.png` — the finished 1024×1024 front page (the entry image).
- `render.py` — draws `entry.png` from `stories.json` with Pillow.
  Run `python3 render.py` to rebuild it, or `python3 render.py check`
  to also verify every map pin sits on land and write a 300 px
  thumbnail to `/tmp/entry-300.png`.
- `stories.json` — the 20 stories: headline, fact line, place,
  coordinates, region, tier, status, and verifying sources.
- `main.ts` — the entry point: copies `entry.png` to `/output`.

## Reproduce

```sh
python3 render.py check   # rebuilds entry.png, 0 warnings expected
```

The render is deterministic: running it twice produces the same bytes.
