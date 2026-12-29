# Can we separate a weak tidal swing from background supply?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/delta-ec-phase-contrast-20261228.html) · Delta salinity · 2026-12-28 · completed

A separate amplitude term barely changed the network result.

## Question

Removing a time shift alone could conflate the strength of the ebb and flood with a persistent bias.

## Method

Use the same regression but include the centered modeled concentration as an additional predictor to account for tidal amplitude. Center by the model mean over the entire preceding 25 hours. Limit the amplitude correction to plus or minus one original swing. Compare the deadbanded constant, its common portion with the original, and a variant retaining the latter only where both successive halves of the phase-corrected residual agree with its sign. Keep all existing support checks. Test a synthetic front with known shift, offset and amplitude.

## Measured

Keep only nominal passes from delta-ec-phase. No prior dates reclassified as independent.

## Results

The artificial tide recovered the imposed 30% amplitude change together with the offset and timing shift.

The fitted, overlapping and sign-consistent estimates reduced mean relative error by 0.387%, 0.386% and 0.385%. Each won 15 of 21 full matched comparisons and 97 of 231 against holding.

## Physics

The procedure adjusts the starting estimate only. Future reading times and the tidal solver remain fixed.

## Prediction

The extra term made little difference to typical errors.

## Decision

Send all three variants to the same instrument screen.

## Limitations

Sturgeon 2.1.3 d4fb95ab plus the earlier guarded Delta restart (research_start.initialize, notebook manifest 8d4000f2). Use all six previous development starts in 2026, August 19, September 3, October 3 and 18 and November 2 at 08 UTC for 336 hours, November 19 at 12 UTC for 332. Use the same issue cutoff, physical clocks and eight stations excluded from the restart. Historical boundaries can be reconstructed after issue. No new real-time skill claims. Do not open the protected reserve. No production change.

These development windows have been examined before. Sensor locations and provisional readings carry uncertainty. Historical forcing can include reconstructed values. No change was deployed.

## Reproduction

Use reproduce.md and receipts.json for run order and input hashes. See matched.md for station support. Full hydraulic and transport reruns need the original private packages.

## Record history

- 2026-12-28 · Registered before evaluating the new candidate.
- 2026-12-29 · Closed the record after the research guest checks. Send all three variants to the same instrument screen.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/delta-ec-phase-contrast-20261228.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/delta-ec-phase-contrast-20261228.json)
