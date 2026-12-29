# Is the tiny gain from parcel positions distinguishable from sensor uncertainty?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/delta-parcel-uncertainty-20261228.html) · Bay-Delta river hydraulics · 2026-12-28 · completed

The tiny parcel advantage depended on a station position and calibration.

## Question

Does the apparent improvement survive an independent change in location or plausible errors in the available measurements?

## Method

Use the two-pass parcel version unchanged. Move the virtual intake by one model cell in each direction. Independently perturb each active instrument by ±3 percent. For each calibration perturbation, rerun the complete guarded reference and parcel candidate with the same scaled input, leaving verification values unchanged. Check support in every window. Reuse exact identity for equal inputs only after comparing every element of the initial state. Keep all seven lead intervals.

## Measured

Require no loss of QUAL wins, mean RMSE and withheld safety on every perturbation relative to its own control. Record exact nulls. With only two active dates and changes under 1 µS/cm do not promote without support on a new period.

## Results

Two of twelve perturbations failed. Shifting a gauge one cell downstream harmed the excluded gauges.

A 3% increase in channel 117 readings reversed the whole-field gain. These are sensitivity tests rather than certified instrument uncertainties.

## Physics

A small phase or concentration offset changes which corrections survive.

## Prediction

Nominal success did not transfer across the proposed stress cases.

## Decision

Reject the update. Preserve existing starting inventory rules.

## Limitations

Sturgeon 2.1.3 d4fb95ab plus the earlier guarded Delta restart (research_start.initialize, notebook manifest 8d4000f2). Use all six previous development starts in 2026, August 19, September 3, October 3 and 18 and November 2 at 08 UTC for 336 hours, November 19 at 12 UTC for 332. Use the same issue cutoff, physical clocks and eight stations excluded from the restart. Historical boundaries can be reconstructed after issue. No new real-time skill claims. Do not open the protected reserve. No production change.

These development windows have been examined before. Sensor locations and provisional readings carry uncertainty. Historical forcing can include reconstructed values. No change was deployed.

## Reproduction

Use reproduce.md and receipts.json for run order and input hashes. See matched.md for station support. Full hydraulic and transport reruns need the original private packages.

## Record history

- 2026-12-28 · Registered before evaluating the new candidate.
- 2026-12-29 · Closed the record after the research guest checks. Reject the update. Preserve existing starting inventory rules.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/delta-parcel-uncertainty-20261228.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/delta-parcel-uncertainty-20261228.json)
