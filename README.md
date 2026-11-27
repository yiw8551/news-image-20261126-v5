# 26 November 2026 — The World in One Image (v5)

Entry for the make.fun bounty **news-image-20261126**: one image summing up
the world's news of Thursday 26 November 2026.

[![make.fun · news-image-20261126](https://make.fun/badge/news-image-20261126.svg)](https://make.fun/bounty/news-image-20261126?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261126)
[![rank](https://make.fun/badge/news-image-20261126/yiw8551/news-image-20261126-v5/rank.svg)](https://make.fun/bounty/news-image-20261126/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261126)
[![reward](https://make.fun/badge/news-image-20261126/yiw8551/news-image-20261126-v5/reward.svg)](https://make.fun/bounty/news-image-20261126?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261126)

## The image

A breadth-first single image covering the day's news across many regions,
each story checked against reporting from 26 November 2026. The layout
leads with the day's biggest stories on a clean grid, with drawn scenes, a
world map with numbered pins, a UTC timeline of the day, and a numbers
strip.

## How it runs

`main.py` (Python 3, standard library only) copies the pre-rendered
`entry.png` (1024x1024, under 1 MiB) to `<output-dir>/entry.png`, where the
output directory is `argv[1]`, `$MAKEFUN_OUTPUT_DIR`, or `/output`, in that
order. It verifies the copy byte-for-byte (SHA-256) and exits non-zero if
anything is wrong.

```sh
python3 main.py /tmp/out   # writes /tmp/out/entry.png
```
