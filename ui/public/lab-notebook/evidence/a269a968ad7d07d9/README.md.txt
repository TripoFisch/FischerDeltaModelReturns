# Sampling variation at Freeport

The original [source inventory](../ssc216_river_bottles_20261230/README.md) identified one source by the exact USGS station at which the model uses optical turbidity. This follow-up uses only total concentrations measured at that site. Each independent comparison unit in the descriptive tables is a sampling date. A local date may include distinct collection methods. Neighboring samples can indicate real changes in the river, a different sampler position, laboratory variability or a combination.

The range is the largest observed concentration minus the smallest among eligible samples on that date using the same collection method. The relative range divides this by the day's median in that method. The median absolute deviation (MAD) measures the middle absolute difference from the visit median. EDI identifies equal-discharge-increment sampling in the source metadata. The entry identified separately as non-isokinetic is kept separate. A date represented by several EDI samples could span different positions and depths. Sample counts do not indicate the number of complete independent cross sections.

These records cannot supply the incoming concentration that was available to a forecast at issue. They do not measure grain fractions or the magnitude of optical instrument error in isolation. A same-position turbidity record and a check of the corresponding laboratory release dates are necessary before testing a new intake conversion.

## Reproduction

Follow the source inventory instructions first, keeping its import paths and the same verified WEB directory. Use fresh scratch files.

```sh
F=tools/validation/ssc216_freeport_spread_20261230
python -B -m pytest -p no:cacheprovider -q "$F/check_visits.py"
python -B "$F/visit_spread.py" "$WEB" "$OUT/visits.json"
cmp "$OUT/visits.json" "$F/visits.json"
```
