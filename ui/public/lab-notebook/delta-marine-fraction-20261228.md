# Could a different amount of fresh water explain the salt error?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/delta-marine-fraction-20261228.html) · Delta salinity · 2026-12-28 · completed

Both additive dilution fractions and geometric mixing improved the unperturbed average.

## Question

An additive channel correction moves a given amount of salt everywhere. An error in dilution should scale with local concentration and could taper as water gets fresher.

## Method

Use the original full-tide offset beyond sensor allowance. Within the prior mean surviving triangles replace a constant change with a fractional dilution relative to the pre-issue mean modeled conductivity plus guarded increment. Bound the ratio to the earlier positivity and growth limits. Test the raw ratio, ratio attenuated by offset squared over offset squared plus mismatch variance, and a logarithmic mixing alternative interpolating the concentration ratio geometrically across each triangle. A fourth alternative applies the attenuated ratio in log space. This is a concentration proxy, not a conversion to seawater fraction.

## Measured

Use the delta-moving-water-weights joint service, hold and physical gates with delta-freshness-guard. No salinity reference selected by geography.

## Results

Linear and logarithmic mixing reduced mean relative error by 0.388% and 0.402%. Weighting by reliability gave 0.320% and 0.323%.

All four won 97 of 231 against holding and 15 of 21 on the full matched dates. Largest increases locally ranged from 3.04% to 4.77%.

## Physics

A fractional increment respects differences in starting concentration. Conductivity has a freshwater background, so the ratio cannot identify the actual seawater fraction.

## Prediction

The unperturbed comparison alone could not show whether the correction depended on a single source.

## Decision

Test all four with the same western input probes.

## Limitations

Sturgeon 2.1.3 d4fb95ab plus the earlier guarded Delta restart (research_start.initialize, notebook manifest 8d4000f2). Use all six previous development starts in 2026, August 19, September 3, October 3 and 18 and November 2 at 08 UTC for 336 hours, November 19 at 12 UTC for 332. Use the same issue cutoff, physical clocks and eight stations excluded from the restart. Historical boundaries can be reconstructed after issue. No new real-time skill claims. Do not open the protected reserve. No production change.

These development windows have been examined before. Sensor locations and provisional readings carry uncertainty. Historical forcing can include reconstructed values. No change was deployed.

## Reproduction

Use reproduce.md and receipts.json for run order and input hashes. See matched.md for station support. Full hydraulic and transport reruns need the original private packages.

## Record history

- 2026-12-28 · Registered before evaluating the new candidate.
- 2026-12-29 · Closed the record after the research guest checks. Test all four with the same western input probes.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/delta-marine-fraction-20261228.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/delta-marine-fraction-20261228.json)
