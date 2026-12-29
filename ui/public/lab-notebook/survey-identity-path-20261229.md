# Would a different surveyed section be mistaken for a bad channel law?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/survey-identity-path-20261229.html) · Field survey identity · 2026-12-29 · completed

A shared slope across likely survey locations reduces large errors but worsens typical area error.

## Question

The archive georeferences only the gauge. Survey crews often move hundreds of metres relative to that marker. Can a lawful estimate account for these different locations?

## Method

Use only prior single-channel training rows. Test a primary log-area and log-width response with fixed signed surface-distance effects in 50-metre bands from the station. Shrink band corrections toward zero with prior weight four. Use known discharge with a Gaussian weight width of 0.5 natural-log unit to predict which band is likely. Compare discharge plus calendar overlap and a ridge fit with one shared physical log-flow slope and band intercepts. Diagnose an unavailable later location separately from the legal estimates. Score the actual recorded sections, including unseen and unknown locations. Do not treat a learned location mixture as a mapped bank.

## Measured

For a prospective candidate require lower station-balanced RMS log errors and median absolute percentage errors for area, width and mean depth in both 2023 and 2024 at matched observations, no station over 5 percent worse, and a paired site interval excluding zero. Discharge and station metadata must be available at the historical origin. Preserve unsupported cases, reverse flow, duplicate and ambiguous visits and any adverse changes. These data are development only. No production change.

## Results

Against the existing 2023 and 2024 area log errors of 0.2969 and 0.3617, the shared slope gave 0.2961 and 0.3374. Width improved from 0.2327 and 0.2480 to 0.2117 and 0.2359. Depth improved from 0.2816 and 0.2884 to 0.2702 and 0.2615.

Typical area errors increased from 12.90% to 14.41% and 12.33% to 14.57%. Even the unavailable true future band gave mixed area errors of 0.3041 and 0.3196 with the shared slope.

## Physics

Signed distance bands may absorb a sampling preference, a changed river bed or multi-channel structure. They are not surveyed cross sections.

## Prediction

The improvement in extreme errors does not transfer to typical area and depth. The method was not selected on the earlier years.

## Decision

Carry the shared slope forward only as an experimental comparator against actual mapped channel paths.

## Limitations

Sturgeon 2.1.3 research using the existing 2017–24 field-channel archive only. All of these dates were already used in prior channel-shape experiments. They are development and diagnostic evidence, even with a chronological fit. No new requests, 2025 rows, protected evaluations, production edits or forecast claims. The field visit time is separate from archive revision or publication time. Later location or channel metadata may describe an outcome but must not enter a predictive estimate.

The numerical tests are isolated research only. No production change. Shape comparisons condition on observed discharge and cannot measure an issued forecast.

## Reproduction

Use an isolated workspace and restore the separately archived 2017–24 survey responses. Follow the offline instructions, then run python -B verify_identity.py all with the separate acquisition cache. Without that cache the source links, results and original public-file checksums remain available.

## Record history

- 2026-12-29 · Registered the comparison before evaluation.
- 2026-12-29 · Completed the registered checks and saved the comparisons and research decision. No operational change.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/survey-identity-path-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/survey-identity-path-20261229.json)
