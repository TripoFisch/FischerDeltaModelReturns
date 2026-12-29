# Would treating CDEC times as daylight-saving labels change the conclusion?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/decker-timestamp-20261229.html) · Bay-Delta river hydraulics · 2026-12-29 · completed

A one-hour change makes the model look better in summer and breaks the agreement with the upper daily reports. November remains early.

## Question

Does Emmaton's event conductivity behave like the CDEC stage clock reported at other stations?

## Method

A separate marsh study raised a summer clock question for CDEC CSV stage. The Emmaton archive uses JSON sensor 100 under the region registry. The adapter reads date and adds eight hours throughout the year. Earlier sampling tests reported a much closer match to Reclamation daily upper means at 07 UTC inclusive of the closing timestamp. This motivates a sensitivity and cannot determine the correct clock by itself.

Test the unmodified UTC labels and a hypothetical interpretation of the same labels as Pacific civil time. Convert each timestamp back to its fixed UTC−8 calendar label, then parse the same wall time in America/Los_Angeles. Do not move a single source value or alter the official benchmark. Reject ambiguous duplicated, missing or out-of-order converted labels. Check the issue calendar and each interval for DST changes. The six prior development replays avoid the fallback transition.

For the six already reviewed daily summary pairs, compare upper and lower reports with complete 96-point aggregates at civil midnight and fixed UTC−8 midnight under both start- and end-inclusive conventions. Publish the count of mean errors within 0.5 µS/cm, this tolerance corresponding to integer rounding. Inspect minimum, maximum and average. These reports may reuse the same probes. Without explicit independent UTC metadata, no choice is authoritative.

On identical overlapping observed target times compare the archived control's Emmaton RMSE, MAE, bias and M2 timing under both label assumptions. Require at least 24 comparisons per interval and 75% for a tide estimate. Use the seven standard intervals. Report the raw QUAL endpoint on the same times for its three overlapping dates as spatial context only. Keep hold and restart timestamps out of the counterfactual because the available samples at issue would also change. Leave the previously reported all-station and competitor results untouched. This is a single-site diagnostic rather than a challenger for selection.

## Measured

Evaluate EMM only. Use corresponding valid readings under both interpretations on all seven windows, with the three corresponding QUAL endpoints as spatial context only. Check six daily pairs under both clocks and both endpoint conventions. Do not change any primary benchmark.

## Results

The frozen Emmaton input uses the event-specific CDEC JSON service with sensor 100 and a fixed eight-hour conversion. Interpreting summer wall times as civil time moved the four summer verification series 60 minutes earlier. The two November series did not change.

At the 07 UTC closing stamp the original calendar reproduces five of six upper daily means within 0.5 µS/cm. Under the alternate labels no mean matches under any tested boundary or endpoint convention.

At common targets the October 18 RMSE fell from 1,006 to 801 µS/cm under the hypothetical clock. Both November peaks remained 2.13 to 2.51 hours early. The alternate clock also improved the two summer DSM2 endpoint comparisons, which use a different modeled location.

## Physics

Stage in the marsh and conductivity at Emmaton come from distinct data paths. Report aggregation and the original probe clock still require confirmation from an independently timestamped source.

## Prediction

A better fit from relabeling one gauge does not demonstrate a physical improvement.

## Decision

Keep all archived labels and scorecards unchanged. Seek independent UTC evidence before changing the JSON adapter.

## Limitations

CSV stage and JSON conductivity can have different source clocks. Reinterpreting only verification times cannot resolve forcing clocks or demonstrate a physical change.

These development windows were examined previously. Historical forcing can include reconstructed values. No protected holdout or production change.

## Reproduction

Use the study's reproduction guide and input receipt, with the original guarded water packages for complete replay. The observations and compact Emmaton predictions are sufficient to check individual readings after the public inputs are restored.

## Record history

- 2026-12-29 · Registered the physical hypothesis, controls and checks before calculation.
- 2026-12-29 · Keep all archived labels and scorecards unchanged. Seek independent UTC evidence before changing the JSON adapter.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/decker-timestamp-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/decker-timestamp-20261229.json)
