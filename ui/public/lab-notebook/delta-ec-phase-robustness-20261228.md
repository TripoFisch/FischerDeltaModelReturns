# Can a timing-aware estimate survive the field checks?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/delta-ec-phase-robustness-20261228.html) · Delta salinity · 2026-12-28 · completed

Resolving the phase protected one instrument test and failed another.

## Question

Small apparent gains can disappear under routine shifts in gauge input.

## Method

Use the joint nominal passes from both phase experiments. Test low437 first, then omit434, low434, low117 and west434 on survivors. Rank eligible passes by smallest mean relative RMSE and then worst loss. If one survives, verify the first candidate under the full 170 paired input stresses under delta-ec-reliability. Record partial runs and stop on failure.

## Measured

No research promotion without complete verification on matched samples including both competitor windows, held gauges, safety and holding.

## Results

Five variants lost a five-day win under a 3% reduction in channel 437. Phase correction with variance weighting raised wins from 14 to 15 in that test.

With the channel 434 input omitted, that last method slipped from 14 to 13 despite a decrease in matched five-day error from 851.02 to 850.89 µS/cm. The three remaining probes passed for that method.

## Physics

Timing uncertainty can overlap concentration uncertainty. It does not compensate for an absent upstream observation.

## Prediction

No phase choice passed the joint gate.

## Decision

Stop without a full run and retain the reference physical model.

## Limitations

Sturgeon 2.1.3 d4fb95ab plus the earlier guarded Delta restart (research_start.initialize, notebook manifest 8d4000f2). Use all six previous development starts in 2026, August 19, September 3, October 3 and 18 and November 2 at 08 UTC for 336 hours, November 19 at 12 UTC for 332. Use the same issue cutoff, physical clocks and eight stations excluded from the restart. Historical boundaries can be reconstructed after issue. No new real-time skill claims. Do not open the protected reserve. No production change.

These development windows have been examined before. Sensor locations and provisional readings carry uncertainty. Historical forcing can include reconstructed values. No change was deployed.

## Reproduction

Use reproduce.md and receipts.json for run order and input hashes. See matched.md for station support. Full hydraulic and transport reruns need the original private packages.

## Record history

- 2026-12-28 · Registered before evaluating the new candidate.
- 2026-12-29 · Closed the record after the research guest checks. Stop without a full run and retain the reference physical model.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/delta-ec-phase-robustness-20261228.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/delta-ec-phase-robustness-20261228.json)
