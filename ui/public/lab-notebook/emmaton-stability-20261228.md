# Can ebb stratification explain the difference between probes?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/emmaton-stability-20261228.html) · Bay-Delta river hydraulics · 2026-12-28 · completed

Varying vertical mixing with density could reproduce a magnitude without reproducing the measured direction.

## Question

Does vertical stability affect the sign and size of the measured conductivity contrast?

## Method

At the same Emmaton section compare the six-lane control with (1) suppression of the vertical exchange when the bottom is denser, using the ratio of potential energy to friction velocity squared, (2) full convective adjustment for heavier upper water and unchanged stable diffusivity, and (3) their combination. Evaluate density at a common temperature with existing practical salinity conversion. Repeat stability plus lag as a separate interaction. Provisional monotone energy weighting 1/(1+g Δρ H / (2ρ u*²)). No fit. Check equal-volume conservation, signed contrast at both local day definitions and original bulk skill.

## Measured

Use west-reversing-columns evidence rules. At least four of six daily contrasts must have correct sign and magnitude within a factor of two, separately for range and mean at both day boundaries. No calibration by depth, day or sensor. Rerun every geometry surviving the screening checks across six dates. Keep forcing and observation masks fixed. Check finite nonnegative tracer and relative transport residual below 1e-6. Reject any supported conductivity RMSE loss above 5 percent on any of seven intervals, fewer wins against holding for all or excluded gauges, or higher mean or median paired percentage RMSE on whole or week two. Use 24 or more readings and compare all 43 stations. Require no discharge RMSE loss above 5 percent at the four sites or more than 15 minutes worse median reversal timing. No tuning to failed windows.

## Results

Stable damping, convective adjustment and their combination missed the factor-of-two range criterion on all six days under both clocks.

With the delayed bed current, the median absolute ratio for daily mean contrast reached 1.26 on daylight days. Only one day met the signed test and no daily range met it.

## Physics

The calculation held temperature fixed. Conductivity supplies only a salinity contribution to density.

## Prediction

Agreement on a typical absolute difference hid failures in sign and timing.

## Decision

Reject the tested vertical mixing changes. Retain signed comparisons on both clocks.

## Limitations

Sturgeon 2.1.3 d4fb95ab plus the earlier guarded Delta restart (research_start.initialize, notebook manifest 8d4000f2). Use all six previous development starts in 2026, August 19, September 3, October 3 and 18 and November 2 at 08 UTC for 336 hours, November 19 at 12 UTC for 332. Use the same issue cutoff, physical clocks and eight stations excluded from the restart. Historical boundaries can be reconstructed after issue. No new real-time skill claims. Do not open the protected reserve. No production change.

These development windows have been examined before. Sensor locations and provisional readings carry uncertainty. Historical forcing can include reconstructed values. No change was deployed.

## Reproduction

Use reproduce.md and receipts.json for run order and input hashes. See matched.md for station support. Full hydraulic and transport reruns need the original private packages.

## Record history

- 2026-12-28 · Registered before evaluating the new candidate.
- 2026-12-29 · Closed the record after the research guest checks. Reject the tested vertical mixing changes. Retain signed comparisons on both clocks.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/emmaton-stability-20261228.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/emmaton-stability-20261228.json)
