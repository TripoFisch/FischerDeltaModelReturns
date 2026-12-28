# Is the excessive tide local to Sutter Slough?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/sutter-common-20261227.html) · River budgets and transport · 2026-12-27 · completed

In the later period Sutter varied by 12.43 m³/s at the gauge and 53.27 in Sturgeon. Steamboat varied by 68.44 and 67.33. The Sacramento series varied by 118.51 and 133.67.

## Question

Does the large flow swing persist at nearby gauges when their timestamps match?

## Method

Intersect all three quarter-hour series within each period. Use the same timestamps for observed discharge, Sturgeon and DSM2. Compute population standard deviations around each series mean.

## Measured

560 matching times for December 5–10 and 955 for December 15–25 at Sutter, Steamboat and the Sacramento at the Delta Cross Channel.

## Results

In the later period Sutter varied by 12.43 m³/s at the gauge and 53.27 in Sturgeon. Steamboat varied by 68.44 and 67.33. The Sacramento series varied by 118.51 and 133.67.

## Physics

The mismatch is concentrated at Sutter. Uniform damping would also change the much closer Steamboat series.

## Prediction

No new forecast was selected.

## Decision

Retain the control. Focus the next hydraulic experiment on the fork and compare velocity and elevation together.

## Limitations

Standard deviation includes other changes in the river. It is not a fitted tidal amplitude. The ZIP file for the full rerun is in the repository.

## Reproduction

Run python verify_diagnostics.py with the neighboring water-trials.zip in the thirtyfirst directory. The attached CSV preserves all station summaries.

## Record history

- 2026-12-27 · Retrospective write-up on 27 December 2026 from preserved reports and evidence. The study date identifies the original review. This page was added later and is not evidence of advance registration.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/sutter-common-20261227.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/sutter-common-20261227.json)
