# How much does the unresolved component choice change current section fits?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/survey-identity-ambiguity-20261229.html) · Field survey identity · 2026-12-29 · completed

Changing the arrival order of simultaneous channels shifts fitted area by up to 30.2% at Yolo Bypass.

## Question

The source has 21 measurements at one timestamp and one number but multiple distinct channel names. The official whole-measurement flow still needs separate confirmation. Is the time-store choice itself materially changing geometry?

## Method

Fit the current production channel law over 2017–22 from the ordinary response order, reverse order, a fixed feature-ID order and timestamp-unique rows only. Compare predictions at earlier flow quartiles and on identical valid single-channel measurements in 2023 and 2024. Show comparable subsets for affected sites. Also use all earlier component rows and a synthetic paired composite formed by summing simultaneous components only, with measured discharge retained in sign, positive combined area and a separate width sum. This last sensitivity cannot enter ranking or stand in for a real cross section. Fit no unverified combined target.

## Measured

For a prospective candidate require lower station-balanced RMS log errors and median absolute percentage errors for area, width and mean depth in both 2023 and 2024 at matched observations, no station over 5 percent worse, and a paired site interval excluding zero. Discharge and station metadata must be available at the historical origin. Preserve unsupported cases, reverse flow, duplicate and ambiguous visits and any adverse changes. These data are development only. No production change.

## Results

At training flow quartiles the largest absolute relative shift in fitted area at Yolo Bypass was 30.2% after reversing ingestion, 35.1% after omitting ambiguous measurements and 14.4% under a hypothetical composite.

At affected stations the original area log errors were 0.3291 and 0.3262 in 2023 and 2024. Reversal gave 0.3445 and 0.3466. A hypothetical sum gave 0.3285 and 0.3387.

## Physics

A stable order does not establish that a single channel represents the entire river. Summing widths across separate paths also needs evidence.

## Prediction

None of the simple choices robustly improves independent single-channel sections in both years.

## Decision

Reject the tie policies as operational corrections. Verify the simultaneous components against a separate whole-flow source.

## Limitations

Sturgeon 2.1.3 research using the existing 2017–24 field-channel archive only. All of these dates were already used in prior channel-shape experiments. They are development and diagnostic evidence, even with a chronological fit. No new requests, 2025 rows, protected evaluations, production edits or forecast claims. The field visit time is separate from archive revision or publication time. Later location or channel metadata may describe an outcome but must not enter a predictive estimate.

The numerical tests are isolated research only. No production change. Shape comparisons condition on observed discharge and cannot measure an issued forecast.

## Reproduction

Use an isolated workspace and restore the separately archived 2017–24 survey responses. Follow the offline instructions, then run python -B verify_identity.py all with the separate acquisition cache. Without that cache the source links, results and original public-file checksums remain available.

## Record history

- 2026-12-29 · Registered the comparison before evaluation.
- 2026-12-29 · Completed the registered checks and saved the comparisons and research decision. No operational change.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/survey-identity-ambiguity-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/survey-identity-ambiguity-20261229.json)
