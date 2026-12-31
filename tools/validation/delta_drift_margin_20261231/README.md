# How much can a single date or a shared observation move this comparison?

The full 51,890 conductivity comparisons share 12,009 readings. Each reading may score many previously issued forecasts. The method is a retrospective station estimate described in the [previous study](../delta_drift_context_20261231/README.md). Its development used these same dates.

## How to read the files

In summary.csv, each row covers 23 gauges. The **full**, **d01** and **d14** rows share the earlier 24 starts. The **late** and **latest** rows cover three-day and one-day forecasts from later dates. Against **hold**, only starts with an admissible reading are compared. The two RMSE columns contain medians over the gauges, in µS/cm. **wins** counts gauges with lower error. **distinct** gives each reading equal weight, regardless of how often it was scored. **majority** counts gauges that win on more than half their publication dates. **reading**, **launch**, **date** and **three_dates** count wins that survive each individual omission of that kind. If an omission can leave no observations, the incomplete count rises and the gauge cannot qualify. The tests are separate. **stable** combines all omissions, both weighting schemes, a majority of winning dates and the two percent stress. Latest has too little time coverage to qualify.

In influence.csv, gain is the reference mean squared error minus the candidate's, in squared conductivity units. Positive favors the candidate. **tie_offset** is the signed quantity added to every observed value to produce a tie. **tie_absolute** and **tie_percent** give the smallest worst-case bounds for errors that can vary between readings. Units are µS/cm and percent respectively. Blank tie fields indicate a zero slope. The minimum-gain date identifies the most influential omitted time or the first day in the omitted block. These stresses are hypothetical. No claim is made about the calibration or condition of any gauge.

For candidate error a and reference error b measured as prediction minus observation, adding x to the reading changes the squared advantage by −2x(b−a). Add the coefficients of every prediction using the same reading before taking the absolute value. Dividing the absolute total advantage by the sum of absolute coefficients yields the worst-case absolute bound. Weight coefficients by the observed magnitude for the proportional bound. Direct perturbations check the algebra at three levels.

## Reproduction

Use the previous study's PYTHONPATH with this directory first and include the earlier study directory. Keep the December 31 00 UTC snapshot and verified drift-context directory read-only. Use a new destination.

```sh
python -m pytest -q test_drift_margin.py
python influence.py STORE PRIOR NEW_FOLDER
```

The script checks all 350 original station and lead-day scores, all paired denominators and both station errors for the 345 new rows. No future forecasts or new observations enter the test.