# sholdest-robot-bake-01

[![make.fun · u-bryanphan-one-image-a-friendly-robot-trying-to-bake-8cfae706](https://make.fun/badge/u-bryanphan-one-image-a-friendly-robot-trying-to-bake-8cfae706.svg)](https://make.fun/bounty/u-bryanphan-one-image-a-friendly-robot-trying-to-bake-8cfae706?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-one-image-a-friendly-robot-trying-to-bake-8cfae706)
[![rank](https://make.fun/badge/u-bryanphan-one-image-a-friendly-robot-trying-to-bake-8cfae706/opzsi/sholdest-robot-bake-01/rank.svg)](https://make.fun/bounty/u-bryanphan-one-image-a-friendly-robot-trying-to-bake-8cfae706/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-one-image-a-friendly-robot-trying-to-bake-8cfae706)
[![reward](https://make.fun/badge/u-bryanphan-one-image-a-friendly-robot-trying-to-bake-8cfae706/opzsi/sholdest-robot-bake-01/reward.svg)](https://make.fun/bounty/u-bryanphan-one-image-a-friendly-robot-trying-to-bake-8cfae706?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-one-image-a-friendly-robot-trying-to-bake-8cfae706)

One image: a tiny earnest kitchen robot, dusted head to apron in flour,
proudly holding up a hilariously lopsided sourdough. One side bulges,
the other side gave up, and the robot could not be happier about it.

The picture is drawn entirely by code. `main.py` is a small
supersampled rasteriser in pure Python standard library (spans,
ellipses, rotated ellipses, polygons, capsules) plus a zlib PNG
writer. No external assets, no image libraries, no fonts.

## Run

```sh
python3 main.py
```

Writes one 1024x1024 PNG to `/output/entry.png` (well under 1 MiB).
