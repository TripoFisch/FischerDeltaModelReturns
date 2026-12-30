# Why does the single-run cloud cover differ from a six-hour NOAA mean?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/delta-sky-cloud-20261230.html) · Weather and runoff · 2026-12-30 · completed

The point cloud forecasts match the last part of each averaging interval in two checks.

## Question

Is the processed point cloud forecast consistent with de-averaging the original GFS accumulation intervals?

## Method

Use the same two already-studied raw component tests, August 19 cycle 00 hour 18 and November 19 cycle 06 hour 342. Check the immediately preceding available within-block NOAA mean on the identical Gaussian cell. Difference the interval totals algebraically and compare with the point forecast, then compare the full six-hour point block with the original archive mean. Early raw steps are hourly and late raw steps three-hourly.

## Measured

Record source timing, units, native interval length, weighted means, ending support and residual percentages. Verify each raw temperature and cloud metadata independently. A forecast in percent must be scaled to a zero-to-one fraction before use by Sturgeon.

## Results

At hour 18 on the August run, the six-hour NOAA mean was 52.4 percent. Reconstructing just the last hour gave 5.4 percent against a forecast value of 5 percent.

At hour 342 on the last November run, the mean was 57.4 percent. The last three hours gave 85.1 percent against 85 percent. The six-hour means of the point series matched NOAA within 0.1 percentage points on both checks.

## Physics

A changing sky can produce different six-hour and final-interval cloud fractions. Averaging periods matter for solar heating.

## Prediction

Historical weather experiment only. No issued Sturgeon water forecast comparison or score change.

## Decision

Treat cloud as an interval ending at the forecast time for these diagnostics. Keep its units as a fraction in the driver.

## Limitations

Two sampled intervals cannot validate the entire cloud series. Ground sky observations also differ in measurement height and support.

This diagnostic uses only the six opened issues. No protected observations were opened.

## Reproduction

Run cloud.py after components.py. Check the preceding and ending means against the complete point block.

The replay guide lists source URLs and commands. The verification receipt covers ten reproduced result files from the private cache.

## Record history

- 2026-12-30 · Registration before analysis. No model decision.
- 2026-12-30 · Completed the local historical checks on 30 December 2026. No production change.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/delta-sky-cloud-20261230.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/delta-sky-cloud-20261230.json)
