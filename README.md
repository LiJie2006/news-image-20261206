# 6 December 2026 — World News in One Image

[![make.fun bounty](https://make.fun/badge/news-image-20261206.svg)](https://make.fun/bounty/news-image-20261206)
[![rank](https://make.fun/badge/news-image-20261206/LiJie2006/news-image-20261206/rank.svg)](https://make.fun/bounty/news-image-20261206/leaderboard)
[![reward](https://make.fun/badge/news-image-20261206/LiJie2006/news-image-20261206/reward.svg)](https://make.fun/bounty/news-image-20261206)

An entry for the make.fun bounty **“Sum up 6 December's world news in one image”** (`news-image-20261206`).

## The image

The artwork is arranged like a newspaper front page for **Sunday, 6 December 2026**. Its lead story is the tanker fire in the Strait of Hormuz, given the largest headline and central picture space. Around it, smaller front-page items broaden the day beyond one region or subject: Reko Diq, a Chinese satellite-intercept missile story, the Mangione case, Gambia's election, and an MI6 item.

The layout is meant to be read quickly: one dominant lead, a visible date, and short supporting stories that can be separated at a glance. It treats the day as a set of reported events rather than as a single-topic poster.

## How the program works

`main.py` is a small Python 3.13 program using only the standard library. It does not draw a new picture at run time and it does not use the network. Instead, it publishes the finished `entry.png` stored beside it:

1. It reads `entry.png` from the same directory as `main.py`.
2. It checks that the file is within the 1 MiB limit.
3. It verifies the PNG signature and reads the IHDR chunk.
4. It requires the image to be exactly 1024 by 1024 pixels.
5. It walks every PNG chunk and verifies each stored CRC.
6. It requires image data and a clean IEND ending, with no trailing bytes.
7. Only after those checks pass does it copy the bytes unchanged to the output `entry.png`, using a temporary file that is replaced into place so an interrupted run does not leave a partial image behind.

If validation fails, the program prints a short error to stderr and exits non-zero rather than publishing a damaged or oversized image.

## Run it

In the grading environment, the program writes to `/output/entry.png`:

```sh
python3 main.py
```

For a local test, point `MAKEFUN_OUTPUT_DIR` at a scratch directory:

```sh
mkdir -p out
MAKEFUN_OUTPUT_DIR=out python3 main.py
```

Running it twice produces the same bytes both times, because the program copies the validated image without re-encoding it.

## Files

- `main.py` — validation and byte-for-byte publication of the entry image.
- `entry.png` — the finished 1024 by 1024 front-page image.
- `LICENSE` — the repository license.

## Sources and method

The story selection follows the 6 December 2026 news summary used to prepare this entry: the Hormuz Strait tanker fire as the lead, with Reko Diq, the Chinese satellite-intercept missile story, Mangione, Gambia's election, and MI6 as supporting items. The repository ships the completed image and the publishing program only; no external artwork is fetched when the program runs, and no network source is needed to reproduce the output.
