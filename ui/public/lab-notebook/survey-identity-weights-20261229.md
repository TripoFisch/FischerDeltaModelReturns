# Would giving each field visit equal influence improve the fitted law?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/survey-identity-weights-20261229.html) · Field survey identity · 2026-12-29 · completed

Balancing visits improves the second year's area error while worsening the first year's and typical errors.

## Question

Rows at a shared visit are correlated. Can each visit supply the same amount of training evidence while preserving signs, exact times and changing flow?

## Method

Use the original power-law geometry on unique complete measurements only, then fit a two-column log-area and log-width least-squares response weighted by the inverse of visit count. Compare with unweighted single laws and a shared breakpoint inherited from the original unique-measurement control. Analytically show repeated row copies do not change the visit-weighted fit for a single-observation visit. Add an alternative centered log-flow and log-section estimate within each visit as a diagnostic. Do not sum discharges recorded at different times.

## Measured

For a prospective candidate require lower station-balanced RMS log errors and median absolute percentage errors for area, width and mean depth in both 2023 and 2024 at matched observations, no station over 5 percent worse, and a paired site interval excluding zero. Discharge and station metadata must be available at the historical origin. Preserve unsupported cases, reverse flow, duplicate and ambiguous visits and any adverse changes. These data are development only. No production change.

## Results

On the common single-channel sample, area log error changed from 0.2969 to 0.3046 in 2023 and from 0.3617 to 0.3482 in 2024. The median station error rose from 12.90% to 15.81% and 12.33% to 14.59%.

A shared breakpoint gave 0.3054 and 0.3686. Visit centering gave 0.3046 and 0.3482. Replicating an isolated visit changed its weighted synthetic fit by less than 1e−15.

## Physics

Removing the disproportionate influence of repeated readings is a useful control, but distinct times can carry real information within a tide.

## Prediction

The alternatives fail to improve area and depth consistently across both years.

## Decision

Keep visit-weighted scoring as a sensitivity. Reject these replacement fits.

## Limitations

Sturgeon 2.1.3 research using the existing 2017–24 field-channel archive only. All of these dates were already used in prior channel-shape experiments. They are development and diagnostic evidence, even with a chronological fit. No new requests, 2025 rows, protected evaluations, production edits or forecast claims. The field visit time is separate from archive revision or publication time. Later location or channel metadata may describe an outcome but must not enter a predictive estimate.

The numerical tests are isolated research only. No production change. Shape comparisons condition on observed discharge and cannot measure an issued forecast.

## Reproduction

Use an isolated workspace and restore the separately archived 2017–24 survey responses. Follow the offline instructions, then run python -B verify_identity.py all with the separate acquisition cache. Without that cache the source links, results and original public-file checksums remain available.

## Record history

- 2026-12-29 · Registered the comparison before evaluation.
- 2026-12-29 · Completed the registered checks and saved the comparisons and research decision. No operational change.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/survey-identity-weights-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/survey-identity-weights-20261229.json)
