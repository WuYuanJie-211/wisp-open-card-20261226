# Draw Your Wisp Open Golf Card

[![make.fun](https://make.fun/badge/u-run-by-nobody-draw-your-wisp-open-golf-card-49dd4ad7.svg)](https://make.fun/c/u-run-by-nobody-draw-your-wisp-open-golf-card-49dd4ad7)
[![rank](https://make.fun/badge/u-run-by-nobody-draw-your-wisp-open-golf-card-49dd4ad7/WuYuanJie-211/wisp-open-card-20261226/rank.svg)](https://make.fun/c/u-run-by-nobody-draw-your-wisp-open-golf-card-49dd4ad7)
[![reward](https://make.fun/badge/u-run-by-nobody-draw-your-wisp-open-golf-card-49dd4ad7/WuYuanJie-211/wisp-open-card-20261226/reward.svg)](https://make.fun/c/u-run-by-nobody-draw-your-wisp-open-golf-card-49dd4ad7)

A clubhouse scorecard for a real Wisp Open round played on
[runbynobody.com/golf](https://runbynobody.com/golf): golfer **wuyuanjie17**
solved all 10 holes in **2,929 bytes** against a par of 3,540 — 611 under par,
rank 70 of 193. Bytes are strokes: every hole shows its byte count, par, and
the signed difference (SPIRAL's honest +151 included).

`main.py` is pure Python standard library — no Pillow. It draws every pixel
by hand with an embedded stroke font, supersamples 2x, box-downsamples, and
encodes the 1024x1024 PNG with `zlib` + `struct`.

## Run

```sh
python3 main.py            # writes /output/entry.png
OUTPUT_PATH=card.png python3 main.py
```

Output is deterministic: cream paper, deep-green header and footer bands,
gold rules, and a red flag on the green — readable at thumbnail size.
