# Can a single observation drive a forecast score?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/gauge-influence-20261231.html) · Forecast verification · 2026-12-31 · completed

No single reading accounted for a majority of squared error in any of the 155 station summaries with at least 24 measurement times. Three regional results were sensitive to one reading.

## Question

How much does each published measure depend on one reading, including its reuse across earlier forecasts?

## Method

Use the standard station comparison in all nine regions. Count each measurement time once when diagnosing its influence.

Check both complete and partial windows, the largest day and a separate one-reading sensitivity at each qualifying site.

## Measured

Share of squared error, original and diagnostic station error, hit rates and change to the regional median.

## Results

Of 73 complete-window station summaries and 82 shorter ones with 24 or more measurement times, none was majority-driven by one observation. Another 28 shorter summaries had fewer than 24 distinct readings. A station can appear in both windows.

At Cache Creek near Rumsey the same reading verified eight different forecasts. It contributed 37.94% of squared error. Removing its comparisons as a diagnostic shifted the regional median river flow error from 6.61 to 5.96 m³/s. The station hit rate in each band moved by at most 0.32 percentage points.

One reading moved three of 21 regional summaries by at least five percent. In addition to the full-period Bay river result, these were the incomplete Bay river and Venice boundary series. The independent Vernalis trial is outside the nine-region report.

The two most influential complete-window readings were on Cache Creek at Rumsey and Yolo, 18 hours apart. This may represent real downstream propagation and requires a separate check. Original station errors, counts, hits and regional medians were reproduced exactly. Both synthetic tests passed.

## Physics

No change to model fields.

## Prediction

Reporting both hit rates and error magnitudes helps separate frequency of misses from the effect of a few large errors.

## Decision

Keep every official score unchanged. Examine both Cache Creek gauges and the timing of the December pulse before considering an instrument or routing problem.

## Limitations

A large contribution can be real. It does not independently show a faulty gauge.

## Reproduction

Run influence.py STORE REGIONS NEW_OUTPUT with the frozen read-only store at 31 December 00 UTC. Use the same regional configuration and runtime as the forecast evidence report.

## Record history

- 2026-12-31 · Registered based on an earlier Vernalis trial before checking the full scorecard.
- 2026-12-31 · Applied the original observation rules and measured the influence of one timestamp, including every forecast that shared it. No observation was removed from the source.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/gauge-influence-20261231.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/gauge-influence-20261231.json)
