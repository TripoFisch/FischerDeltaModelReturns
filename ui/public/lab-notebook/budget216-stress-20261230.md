# Will the step detector survive a new issue clock, instrument drift and missing data?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/budget216-stress-20261230.html) · Bay-Delta freshwater budgets · 2026-12-30 · completed

Vernalis and Ripon consistently benefited in the first day. The broader stable-step improvement failed the timing and sensor checks.

## Question

Does the same rule consistently beat holding when different starts dominate, data arrive later or the meters disagree?

## Method

Keep all seven development starts. Re-evaluate the original rule on nominal zero, one, three, six, twelve and 24 hour reporting lags and against controls with one side delayed or gapped.

Remove one full forecast start across all sites at a time. Check the shared target error needed to reverse the paired squared error advantage at each station.

## Measured

Report coverage, paired error, adverse sites, deleted-date outcomes, sensor sensitivity and numerical conservation. Require both original numerical criteria and stability to the prescribed stresses.

## Results

At Vernalis every disturbance retained at least a 17.72% first-day gain. At Ripon the corresponding minimum was 28.14%.

Individually adverse verification errors would need to reach roughly 8.7% at Vernalis and 6.3% at Ripon to erase their nominal first-day gains at fixed predictions.

Omitting a single date caused Colusa first-day error to more than double. At long input delays up to two of the 105 cases lost support.

## Physics

All measured-input forecasts closed numerically. The measurement envelope is a sensitivity bound at fixed predictions and does not establish instrument accuracy.

## Prediction

Three of twelve timing and gauge panels, including the original, and two of seven omitted-date panels passed. A six-hour lag turned the original four-site 1.05% two-week gain into an 8.26% loss.

## Decision

Reject broad promotion. Keep the pair of first-day leads available for independent shadow trials and investigate a physically limited incoming signal.

## Limitations

Stress ranges are illustrative. Archived ingestion timestamps postdate the nominal issues. Seven overlapping histories cannot certify future forecast skill.

All source dates were used in earlier development. Overlapping histories, later retrieval and assumed sensor stresses limit generalization.

## Reproduction

Follow the offline reproduction guide. Run the synthetic checks, rerun the analysis on the trusted archives and compare the resulting aggregate files exactly.

## Record history

- 2026-12-30 · Registered before evaluation at 18:12 UTC.
- 2026-12-30 · Closed at 18:13 UTC. Reject broad promotion. Keep the pair of first-day leads available for independent shadow trials and investigate a physically limited incoming signal.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/budget216-stress-20261230.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/budget216-stress-20261230.json)
