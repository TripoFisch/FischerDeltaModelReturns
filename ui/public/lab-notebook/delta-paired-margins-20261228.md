# How big are the differences from DSM2 and from measured water?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/delta-paired-margins-20261228.html) · Bay-Delta river hydraulics · 2026-12-28 · completed

Sturgeon had lower error on 14 of 21 historical conductivity comparisons. Two station locations warrant caution.

## Question

Where do we miss conductivity, and which rankings depend on a point measurement or scale?

## Method

Use only the three matched raw QUAL archives from slough-qual-window. Require identical observed arrays and quarter hours and check the 53-input manifest. Separate Emmaton because the sample is in a different place. Report each model RMSE, MAE and signed bias, paired absolute and percent margin and number of readings at each of seven sites at days 1 to 5, week two and full window. Compare holding on common support. Summarize station-run mean RMSE, median paired percentage and equal-pair wins. Report whole-run wins under ±3 percent observed conductivity shifts and deleting one most influential sample. Repeat with each candidate. No arbitrary tie radius or assumed hardware spec.

## Measured

A smaller paired RMSE wins. Report exact differences even when the order is sensitive. Separate raw predictions from diagnostic perturbations. No use of the best result in hindsight to generate a prediction.

## Results

The mean of the 21 station errors was 853.08 µS/cm for Sturgeon and 859.41 for DSM2 QUAL. The median winning margin was 6.28%. The median loss was 0.40%. Holding the issue reading beat Sturgeon ten times.

Removing Port Chicago and Prisoners Point leaves ten wins in fifteen cases. Sturgeon averaged 607.94 and QUAL 616.17 µS/cm. The models used different initial states.

## Physics

Comparisons describe the whole transport system at common output times. They cannot isolate a channel algorithm.

## Prediction

The three distinct windows share a season and historical forcing, limiting generalization. See matched.md and magnitudes.md for all margins.

## Decision

Retain the complete historical table and a location sensitivity. Keep Emmaton separate and use no real-time claim.

## Limitations

Sturgeon 2.1.3 d4fb95ab plus the earlier guarded Delta restart (research_start.initialize, notebook manifest 8d4000f2). Use all six previous development starts in 2026, August 19, September 3, October 3 and 18 and November 2 at 08 UTC for 336 hours, November 19 at 12 UTC for 332. Use the same issue cutoff, physical clocks and eight stations excluded from the restart. Historical boundaries can be reconstructed after issue. No new real-time skill claims. Do not open the protected reserve. No production change.

These development windows have been examined before. Sensor locations and provisional readings carry uncertainty. Historical forcing can include reconstructed values. No change was deployed.

## Reproduction

Use reproduce.md and receipts.json for run order and input hashes. See matched.md for station support. Full hydraulic and transport reruns need the original private packages.

## Record history

- 2026-12-28 · Registered before evaluating the new candidate.
- 2026-12-29 · Closed the record after the research guest checks. Retain the complete historical table and a location sensitivity. Keep Emmaton separate and use no real-time claim.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/delta-paired-margins-20261228.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/delta-paired-margins-20261228.json)
