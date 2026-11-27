# The World in One Day — Thursday 26 November 2026

[![make.fun · news-image-20261126](https://make.fun/badge/news-image-20261126.svg)](https://make.fun/bounty/news-image-20261126)
[![rank](https://make.fun/badge/news-image-20261126/akbare12/news-26-b250-numbers/rank.svg)](https://make.fun/bounty/news-image-20261126)
[![reward](https://make.fun/badge/news-image-20261126/akbare12/news-26-b250-numbers/reward.svg)](https://make.fun/bounty/news-image-20261126)

One image summing up the world's news of Thursday 26 November 2026:
36 stories across 8 regions, as a newspaper front page.

## The day

- **Macy's 100th Thanksgiving Day Parade postponed by storm** — the first
  weather postponement in the parade's history; rescheduled to Saturday
  28 November, 08:30 ET, as 60 mph gusts threaten the giant balloons.
- **India marks 18 years since the 26/11 Mumbai attacks** — tributes at the
  Taj and Gateway of India for the 166 killed in 2008; Mumbai on high alert.
- **Gukesh holds Sindarov in a 60-move Game 3 draw** — Rio Variation surprise
  5...Be7 at the Fondation Martin Bodmer, Cologny; the match stands 1.5-1.5.

Plus Gaza, Kyiv, the Bogor mine flood (13 dead, 13 missing), the UK's net
migration falling to 77,000, the FCC clearing SpaceX's 1M orbital data
satellites, and 21 more stories in ALSO — with a dotted world map, numbered
pins, a UTC timeline, a DATE CHECK box for stories that are *not* 26 November
news, and a HOW SURE legend (C = confirmed, R = reported, CL = claim).

## Sources

Reuters, AP, AFP, BBC, ONS, KCNA, Chess.com, FIDE, NPR. Every card carries
its source; each story is marked [C] confirmed (2+ outlets), [R] reported
(1 outlet), or [CL] claim (one side, unverified). The DATE CHECK box lists
stories deliberately excluded because they happened on other days: the Cairo
tanker blast (25 Nov), the Cartagena hostages freed (25 Nov), Huawei found
guilty (24 Nov), the Trump-Putin-Xi Shenzhen summit (19 Nov), and Nvidia
shares -3.91% at the Wednesday close (25 Nov).

## Files

- `entry.png` — the submitted image (1024x1024, under 1 MiB).
- `gen.py` — the build-time renderer (Pillow) that draws the front page.
- `main.py` — the entrypoint: stdlib-only, copies `entry.png` to
  `MAKEFUN_OUTPUT_DIR` with mode 0644 so the scorer can read it.
  No network, no third-party imports.

## Build

```sh
python3 gen.py          # renders entry.png
MAKEFUN_OUTPUT_DIR=out python3 main.py   # copies it to out/entry.png
```

## License

MIT — see `LICENSE`.
