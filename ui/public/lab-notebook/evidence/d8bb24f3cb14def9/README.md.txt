# Two gauges near a channel junction

![Sherman Island and Emmaton station and model positions](map.svg)

The registered Sherman Island to Emmaton path uses 434 and 495. Channel
433 also meets them at node 353. The mapped transect through Emmaton
spans water also represented by the main axis. Treat the mapped width as
a shoreline check, never a replacement for the hydraulic section.

The three CDEC station cards in positions.json report sensor 100 event
availability. They have different delivery sources. The cards do not
confirm an instrument depth or explicitly specify a clock correction.
Public metadata can change. The archived HTML and geometry archive stay
outside the repository. HTML hashes pin the exact historical extraction.
A fresh public download can differ and must not silently replace a pin.

Use the [reach timing environment](../salt_clock_reaches_20261230/README.md),
an empty scratch OUT, and CARDS containing the three frozen HTML files.
To capture the original public pages separately, the optional cards.py
takes a new destination directory. The remaining steps are offline.

```sh
GH=tools/validation/salt_emmaton_geography_20261230
export PYTHONPATH="$PWD/$GH:$PWD/tools/validation/heat216_optics_20261230:$PYTHONPATH"
python -m pytest -q "$GH" "$GZ"
python "$GH/section_cards.py" "$CARDS" "$EXTRACT" > "$OUT/positions.json"
cmp "$GH/positions.json" "$OUT/positions.json"
python "$GH/lag_scale.py" "$OUT/positions.json" > "$OUT/scales.json"
python "$GH/reach_map.py" "$EXTRACT" > "$OUT/map.svg"
for f in scales.json map.svg
do
  cmp "$GH/$f" "$OUT/$f"
done
```

All distances are metres in EPSG 32610. Positive lateral displacement
is left when looking along the registered direction. The local normal
uses two points up to 25 m either side. Width is the contiguous water
segment through the centerline. A segment meeting the outer limit of the
three-kilometre transect on either side has unknown width. The global
water multipolygon has overlapping parts. The calculation takes the
local union of its valid parts without changing the original shore data.

The scale table divides route length by signed delay in seconds. It
suppresses delays shorter than 15 minutes and unstable fitted estimates.
A sign reversal or a physically implausible magnitude exposes the limits
of that translation hypothesis. These numbers are not velocity readings.
