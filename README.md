# news26 v5 — one day's world news, neat and complete

[![bounty](https://make.fun/badge/news-image-20261126.svg)](https://make.fun/bounty/news-image-20261126)
[![rank](https://make.fun/badge/news-image-20261126/Ryukein19/news26-v5/rank.svg)](https://make.fun/bounty/news-image-20261126)
[![reward](https://make.fun/badge/news-image-20261126/Ryukein19/news26-v5/reward.svg)](https://make.fun/bounty/news-image-20261126)

Fresh entry for **news-image-20261126** ("Sum up 26 November's world
news in one image"), built with the judge-brief method: the design is
derived from the 5 criteria verbatim in the comp's RULES.txt, not from
leaderboard patterns. No code or layout was copied from v1, v2, v3, v4,
or any other entry; every line was written fresh in-session.

## Run

```sh
python3 main.py            # writes /output/entry.png (1024x1024)
```

Stdlib only. Deterministic: two runs produce identical bytes.
No network, no fonts from disk.

## Verification (2026-11-28 ~06:40 WIB, builder)

- Deterministic: two runs byte-identical.
  SHA-256 `27e241763349085847399c18d8e67f72241be8fba645ddfe5fa96a8afed61181`,
  30,030 bytes, 1024x1024. Same SHA via `OUTPUT` override and via the
  default `/output/entry.png` path.
- Content: 28 stories (4 illustrated features + 24 list rows), 7 regions
  (N. America, S. America, Europe, Middle East, Africa, Asia, Oceania).
  30+ was not reachable: the verified 26 Nov pool holds only 24 distinct
  list stories once wrong-day items are excluded, and legibility at 300px
  was kept ahead of count per the brief.
- 300px check: true 300x300 Lanczos downscale viewed by the builder.
  Masthead, all 4 feature headlines and every story line-1 (red place +
  navy headline, scale 4) read at 300px. Line-2 details (scale 3) soften
  at 300px by design — line 1 carries each story's news on its own.
- Number sweep: every figure appears once with one value, except
  same-digit/different-meaning pairs — `1.6TN` (EU budget) vs `1.6BN`
  (Suriname gas), `2` killed vs `5-2` vote, `1` year on vs `1` crew dead,
  `11` detained vs `26/11` date, `26` in `26/11` vs the `26 NOVEMBER`
  masthead date. No figure is given two conflicting values anywhere.
- Known warts: parade feature keeps gusts (60-65 mph) but drops the
  "nearly 1M without power" line for space; drone feature attributes
  Italy's claim but omits "Iran denies"; summit feature text carries no
  literal "EU" (the EU flag in the scene carries it).
