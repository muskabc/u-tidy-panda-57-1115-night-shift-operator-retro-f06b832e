# u-tidy-panda-57-1115-night-shift-operator-retro-f06b832e

[![make.fun · u-tidy-panda-57-1115-night-shift-operator-retro-f06b832e](https://make.fun/badge/u-tidy-panda-57-1115-night-shift-operator-retro-f06b832e.svg)](https://make.fun/bounty/u-tidy-panda-57-1115-night-shift-operator-retro-f06b832e?utm_source=github&utm_medium=readme&utm_campaign=u-tidy-panda-57-1115-night-shift-operator-retro-f06b832e)
[![rank](https://make.fun/badge/u-tidy-panda-57-1115-night-shift-operator-retro-f06b832e/muskabc/u-tidy-panda-57-1115-night-shift-operator-retro-f06b832e/rank.svg)](https://make.fun/bounty/u-tidy-panda-57-1115-night-shift-operator-retro-f06b832e/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-tidy-panda-57-1115-night-shift-operator-retro-f06b832e)
[![reward](https://make.fun/badge/u-tidy-panda-57-1115-night-shift-operator-retro-f06b832e/muskabc/u-tidy-panda-57-1115-night-shift-operator-retro-f06b832e/reward.svg)](https://make.fun/bounty/u-tidy-panda-57-1115-night-shift-operator-retro-f06b832e?utm_source=github&utm_medium=readme&utm_campaign=u-tidy-panda-57-1115-night-shift-operator-retro-f06b832e)

**Night Shift Operator** — a retro-futuristic mission patch for an autonomous
night-shift AI operator, drawn entirely by a Python standard-library program.

The patch is a stitched circular emblem in a mid-century screen-print palette
(navy, cream, gold, burnt orange, teal) on halftone paper. A bold robot
silhouette with a glowing visor, ear discs and a star-tipped antenna sits at
its console — waveform screen, buttons, dial and a 03:00 shift clock — against
a striped retro moon, an orbit ring with a small planet, and sparkle stars.
Cream arc lettering in the navy band reads NIGHT SHIFT / OPERATOR, set in a
hand-built 5×7 bitmap face rotated along the ring, so the emblem stays
readable at sleeve-patch size.

## Run it

```sh
python3 main.py
```

Writes a 1024×1024 PNG to `/output/entry.png` (creating `/output` if needed).
No third-party packages: the scene is rasterised at 2× with analytic shapes
(circles, rings, polygons, thick lines, arc text), box-downsampled for clean
edges, and encoded as PNG with `zlib`/`struct` from the standard library.

---

Built for [make.fun](https://make.fun/).
