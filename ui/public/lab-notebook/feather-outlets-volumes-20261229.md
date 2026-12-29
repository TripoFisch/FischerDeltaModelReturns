# How much water actually leaves Thermalito Afterbay?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/feather-outlets-volumes-20261229.html) · Feather River outlet temperatures · 2026-12-29 · completed

The fish barrier and Afterbay feeds report hourly water volumes.

## Question

Does CDEC hourly volume mean one hour of water or a rate expressed over a day?

## Method

Check the fish barrier volume 46 against concurrent discharge 20. Test an hour and a full day as the reporting interval for Afterbay 272 using the earlier downstream THA 85 total release and fish barrier flow plus or minus the hatchery. Retain separate clocks and compare offsets. No claim of a verified afterbay flow if the two sites disagree.

## Measured

Require one conversion to reproduce paired sensor behavior with at least a tenfold reduction in relative absolute disagreement at the fish barrier and plausible independent release balance closure at the outlet. Never silently fill missing values.

## Results

Hourly conversion at the fish barrier gave relative absolute disagreement of 0.014%, 0.025% and 0.044% in the three summers. A full-day conversion gave about 95.83% each time.

Applying the hourly conversion at the Afterbay reduced total-release disagreement from 60.80% to 3.86% in 2023, 76.62% to 0.11% in 2024 and 81.10% to 0.24% in 2026.

## Physics

A nearby hatchery volume record has a different caption. Its 24-hour convention would sharply understate these two measurements.

## Prediction

This establishes the conversion for the accounting tests only. A reported total may share its inputs.

## Decision

Use the hourly conversion for these sensors. Preserve separate metadata for others.

## Limitations

Historical Feather River investigation. Dates ending June 16–17, 2024 and June 15–17, 2026 were known failures and are explicit diagnostics. The broader 39 starts per year in May, June and July were studied previously. Use no 2025 observations. Only documented station matches and issue-eligible predictors may support forecasts. Measured future inputs diagnose the process only. Temperature screens are water conditions and cannot establish fish exposure or operational cause. No production change.

The later measurements were already known for the downstream stations. The new branch records were locked separately. Reconstructed issue-hour inputs cannot establish original reporting delays.

## Reproduction

Follow the isolated offline replay with matching Feather River archives and run python -B verify_outlets.py all. The public check requires no provider data.

## Record history

- 2026-12-29 · Registered the comparison before evaluation.
- 2026-12-29 · Completed the registered checks and saved the comparisons and research decision. No operational change.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/feather-outlets-volumes-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/feather-outlets-volumes-20261229.json)
