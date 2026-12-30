# How much could a gauge calibration shift change the apparent gains?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/budget216-calibration-20261230.html) · Bay-Delta freshwater budgets · 2026-12-30 · completed

Independent but time-consistent station scale errors preserved all eight original and later comparisons at ±5%. Allowing receiver drift changed two conclusions.

## Question

Are the upstream delivery advantages robust to unknown but consistent station calibration, and how vulnerable are they to drift between the issue and verification?

## Method

Rebuild the independent fixed route for both inlets under one-hour reporting lag. Reproduce the original seven full releases and all shifted daily and weekly errors before using response decompositions.

Try every combination of independent 5% station gain signs with a common gain at the same gauge over both prefix and verification. Separately, allow the receiver to change gain across the cutoff. Keep the same frozen prediction method and no retuning.

## Measured

Show unperturbed RMSE and volume accounting, corner-specific paired squared-error gain, least favorable calibration and break-even stress. Leave all ordinary scores unchanged.

## Results

Across the original seven starts and later daily and weekly issues, all eight fixed-calibration comparisons retained positive paired squared-error advantage.

The earliest adverse discontinuity for later Freeport starts was ±4.72% on the first day and ±3.64% over a week. These are independent scale bounds on the two sides of issue.

The least favorable Vernalis first-day discontinuity reached break-even at ±5.24% on the original starts.

## Physics

A common station calibration affects both the prior hold and its later verification. A discontinuity changes their difference much more directly.

## Prediction

Under the constructed discontinuity, three of sixteen Freeport daily combinations and four weekly combinations erased the direct-route advantage. No original Freeport or Vernalis comparison reversed at 5%.

## Decision

Keep the raw score and independent-target safeguards. Track stable calibration separately from possible drift, without inferring a real instrument fault.

## Limitations

Five percent is an explicit stress scenario, not a certified uncertainty for any gauge. Timing, depth, fouling, random outliers and missing reports require other controls.

The combinations are a sensitivity calculation. Counts of box corners do not estimate a probability or sensor precision.

## Reproduction

Follow the offline reproduction guide. Run the synthetic checks, rerun the analysis on the trusted archives and compare the resulting aggregate files exactly.

## Record history

- 2026-12-30 · Registered before evaluation at 19:08 UTC.
- 2026-12-30 · Closed at 19:10 UTC. Keep the raw score and independent-target safeguards. Track stable calibration separately from possible drift, without inferring a real instrument fault.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/budget216-calibration-20261230.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/budget216-calibration-20261230.json)
