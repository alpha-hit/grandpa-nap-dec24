# One Image: Grandpa Napping Through His Own Birthday Surprise

A single warm, funny image for the make.fun free bounty
`u-nenkmaulana98-ops-one-image-grandpa-napping-through-3e695401` ($2).

Grandpa is fast asleep in his favourite teal wingback armchair — blanket
over his lap, glasses slipped down his nose, droopy party hat flopped
over, sleep-bubbles rising — while his whole family freezes mid-surprise
around him: his daughter advancing with a lit birthday cake, his son
with both arms thrown up mid-cheer, a granddaughter clutching her cheeks
in a whisper-scream, and a grandson blowing a party horn straight at
him. Balloons, bunting, confetti and streamers burst around the calm
centre. No text needed; it reads in one glance.

Three concepts were considered (see the `main.py` docstring); the drawn
one is "The Frozen Shout" — biggest sleeper, biggest expressions,
instant contrast between the celebration and the peaceful middle.

## How it is made

`main.py` is deterministic and standard-library only:

- The scene is drawn with hand-rolled span-fill primitives (ellipses,
  rounded rectangles, polygons, capsules, arcs, stars) on an RGB
  bytearray canvas at 2x supersampling.
- It is box-downsampled to 1024x1024 and written as a PNG using
  `struct` + `zlib` — no image libraries.
- Confetti placement uses a fixed seed, so every run produces the
  identical `entry.png`.

## Run

```sh
python3 main.py
```

Writes `entry.png` to `$MAKEFUN_OUTPUT_DIR` if set, else `/output` when
that directory exists, else the current directory. A pre-rendered
`entry.png` (1024x1024) is included in this repo.

## License

MIT — see `LICENSE`.
