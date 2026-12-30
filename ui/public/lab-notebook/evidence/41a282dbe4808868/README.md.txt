# Can tide shape and the last meter reading improve conductivity forecasts?

We kept the [earlier historical clocks](../bay_tide_window_20261229/README.md)
and compared against its equal average of tidal lag and guarded echo.
This is a station estimate using only observations timestamped through
launch. We cannot establish when each reading arrived. There is no change
to solver salt content or to issued forecasts.

## What was tested

A 97-quarter moving mean separates slow background from excursions.
Transfer ranks the predicted excursions, matches the recent fortnight's
distribution and restores the forecast spread and mean before a half blend.
The two alternatives relax a daily background difference over 25 hours or
take only the background from lag and only the fluctuations from echo.
The [results](report.txt) show no consistent gain across calendar groups.

The [second study](../salt_launch_memory_20261230/report.txt) instead
estimates the mismatch at launch by extrapolating back from the first two
forecast points. When the observation is at most one quarter hour old,
the correction decays over half of a 12.4206 hour tide. Other trials fade
a last-reading hold to zero over a quarter tide or relax the difference
between ten-percent trimmed 25-hour means over one tide. The short offset
helped day one on average in both later calendars but had large local losses.
None of these trials established a better day 14.

## Reading the tables

Each row in stations.csv represents one site, issue and lead interval.
The value is in µS/cm. Compute RMSE and absolute error at each site first,
then average equally in groups.json. The original screen needs 24 measured
quarters. Dense requires at least 80% too. The comparison table verifies
3,354 earlier rows, including every unsupported entry. Day 14 in November's
last case has only 80 possible quarters. The earlier cut uses only its first
seven forecast days. It overlaps the existing historical training periods.
The seasonal tests are challenges on reused dates, not independent live trials.

## Reproduce

Start with private archives from the [original replay](../bay_tide_window_20261229/reproduce.md).
Set PRIOR_MEM to its earlier salt-memory directory and TW_CACHE to the window
archive. Set L to private scratch. The forecasting process checks source hashes
and denies target reads. Scores are calculated in a separate process after
the prediction digests match the submitted receipts.

```sh
SW=tools/validation/salt_wave_shape_20261230
SL=tools/validation/salt_launch_memory_20261230
export PRIOR_MEM TW_CACHE OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
export PYTHONPATH="$PWD/$SW:$PWD/$SL:$PYTHONPATH"
mkdir -p "$L/shape" "$L/launch"
python "$SW/freeze_shape.py" "$L/shape"
cmp "$L/shape/receipts.json" "$SW/receipts.json"
python "$SL/launch.py" forecast "$L/launch"
cmp "$L/launch/receipts.json" "$SL/receipts.json"
python "$SW/score_shape.py" "$L/shape" "$L/shape" > "$L/shape/report.txt"
python "$SL/launch.py" score "$L/launch" > "$L/launch/report.txt"
for f in stations.csv report.txt groups.json; do
  cmp "$L/shape/$f" "$SW/$f"
  cmp "$L/launch/$f" "$SL/$f"
done
python -m pytest -q "$SW/test_shape.py" "$SL/test_launch.py"
```

Both studies repeated exactly. The nine tests include missing data, age
limits, a blocked input, lead clocks and a station-weighting check.
