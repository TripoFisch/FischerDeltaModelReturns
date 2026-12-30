# Checking the time basis at Emmaton

[Clock choices](clock.md) were frozen before the comparison.
Use the [reach timing setup](../salt_clock_reaches_20261230/README.md)
and the original six observation arrays, with an empty OUT.

```sh
GI=tools/validation/salt_emmaton_depth_clock_20261230
export PYTHONPATH="$PWD/$GI:$PYTHONPATH"
python -m pytest -q "$GI" "$GZ"
python "$GI/check_sonde.py" sources > "$OUT/sources.json"
cmp "$GI/sources.json" "$OUT/sources.json"
python "$GI/check_sonde.py" check > "$OUT/review.json"
cmp "$GI/review.json" "$OUT/review.json"
```

Each day lists signed differences in minimum, average and maximum
conductivity in µS/cm, first against the upper probe and then the lower.
Keys 7 and 8 are UTC ending hours. Calendar day boundaries never move
the underlying event timestamps. The two depth summaries contain no
paired event measurements. The timing columns compare the event series at
Sherman Island and Emmaton. Positive lag means Emmaton peaks later.
The civil offset only describes the local season.
