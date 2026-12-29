# Can the new geography and visit estimators beat earlier alternatives on identical field observations?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/survey-identity-transfer-20261229.html) · Field survey identity · 2026-12-29 · completed

The earlier two years again favor recency weighting. It fails the later broad check.

## Question

The earlier weighted model and method-aware model won early selection but failed to transfer in both years. Does preserving the physical survey identity change that picture?

## Method

Treat all 2017–24 inputs as development. Rank only legal candidates on 2017–20 fits scored on 2021 and 2022 combined. Use equal station mean of squared log residuals before taking the root, then mean over area, depth and width. Include the unchanged predeclared production time order control and earlier finalists. Hold the same candidate across all final refits through 2022 on previously seen 2023 and 2024 surveys. Require positive, single-channel matched measurements and report every lost station. Include 4,000 paired draws by station with seed 261229 and control changes at the individual site. Hash all scoring scripts before these comparisons. Do not treat any result as a fresh holdout.

## Measured

For a prospective candidate require lower station-balanced RMS log errors and median absolute percentage errors for area, width and mean depth in both 2023 and 2024 at matched observations, no station over 5 percent worse, and a paired site interval excluding zero. Discharge and station metadata must be available at the historical origin. Preserve unsupported cases, reverse flow, duplicate and ambiguous visits and any adverse changes. These data are development only. No production change.

## Results

On the common 2021–22 sample the 365-day half-life law scored 0.3100 versus 0.3420 for the original mean log error across area, width and depth. The chosen law was fixed before the 2023–24 refit.

Later area log error changed from 0.2969 to 0.3538 and 0.3617 to 0.3485. It improved 12 of 26 and 15 of 30 stations, with losses above 5% at 11 and eight. The 2023 station-resampled area improvement interval is wholly negative.

## Physics

An evolving bed can favor recent surveys, but removing older evidence can also discard the only comparable flow regimes.

## Prediction

The 2023 area and depth regressions and mixed 2024 results rule out the selected challenger. Several alternatives improve subsets only.

## Decision

Keep the current model and preserve the unfavorable comparisons without a second choice on these same observations.

## Limitations

Sturgeon 2.1.3 research using the existing 2017–24 field-channel archive only. All of these dates were already used in prior channel-shape experiments. They are development and diagnostic evidence, even with a chronological fit. No new requests, 2025 rows, protected evaluations, production edits or forecast claims. The field visit time is separate from archive revision or publication time. Later location or channel metadata may describe an outcome but must not enter a predictive estimate.

The numerical tests are isolated research only. No production change. Shape comparisons condition on observed discharge and cannot measure an issued forecast.

## Reproduction

Use an isolated workspace and restore the separately archived 2017–24 survey responses. Follow the offline instructions, then run python -B verify_identity.py all with the separate acquisition cache. Without that cache the source links, results and original public-file checksums remain available.

## Record history

- 2026-12-29 · Registered the comparison before evaluation.
- 2026-12-29 · Completed the registered checks and saved the comparisons and research decision. No operational change.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/survey-identity-transfer-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/survey-identity-transfer-20261229.json)
