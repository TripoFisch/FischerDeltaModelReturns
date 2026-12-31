# Continuing the final hours of a river forecast

Use the [seasonal archive](../river_seasons_20261231/README.md) environment with the [expanded deterministic cases](../river_duplicate_columns_20261231/README.md). Include the river_seasons_20261231 directory and this folder on PYTHONPATH. The control digest is the same one used in [river recession](../river_recession_20261231/README.md).

```sh
q=tools/validation/river_storm_traces_20261231
python -m pytest -q "$q/test_traces.py"
python "$q/trace_archive.py" "$raw" 90
python "$q/traces.py" seal "$expanded/forecasts.jsonl" "$raw" "$new"
python "$q/traces.py" verify "$new" "$store/fdmr.sqlite" "$expanded/stations.csv"
```

The [California Nevada River Forecast Center hourly ensemble archive](https://www.cnrfc.noaa.gov/ensembleHourlyProductCSV.php) supplies QINE in thousands of cubic feet per second. Use the file fingerprints in receipt.json. The code converts to cubic metres per second and treats ensemble members as positions within a single file. The number can vary by issue. A calendar-year label or a match across basins would need independent evidence.

The station table includes early and late scores on the exact hours shared with the agency ensemble. The full network tables retain the daily control on starts that lack an eligible ensemble. For an abbreviated forecast, only our trial carries its final value forward. No agency gets a score on those extra hours. Look at support.csv for availability, intervals.csv for hourly coverage and width, and cases.csv for large missed flows. The signs in cases.csv are prediction minus measurement.

These are retrospective checks. Previously examined starts and three overlapping receipt dates cannot establish performance for the next storm.
