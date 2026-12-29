# Do the hydraulic alternatives help against the archived DSM2 run?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/slough-qual-window-20261228.html) · Bay-Delta river hydraulics · 2026-12-28 · completed

The local guarded model beat raw DSM2 QUAL on 14 of 21 interior station runs on the three shared dates.

## Question

Where are quarter-hour conductivity errors higher than raw DSM2 QUAL on the starts both archives actually share?

## Method

Use only October 3 and 18 and November 2 from the prior matched archive, with its October 18 reused development case. Do not open any protected data. Match the eight excluded station names, timestamps and exact verification readings. Compare guarded Sturgeon and all resistance, area and residence-time alternatives against the same QUAL and holding samples. Check full, first five days and second week for each pair, in microsiemens per centimetre. Sturgeon uses recent data elsewhere. QUAL ran from an August cold start and uses its own station endpoints. Separate any differences in sampling location.

## Measured

Require archive and trace hashes, equal observations and clocks and 24 common samples. Report both unadjusted shared-station results and support exclusions. Do not use for promotion. No extrapolation to other dates or issued forecasts.

## Results

All 53 shared input hashes, timestamp arrays and observed readings matched. At seven interior stations the guarded model won 14 of 21 over the first five days, the full 14 days and week two separately. It beat holding on 11 of 21 over 14 days.

The Emmaton comparison favored Sturgeon on three dates at different sample positions. No paired QUAL output was available here for Liberty Island, Threemile or Rio Vista. The tables show each experimental method separately. The travel-time curve changed the 14-day QUAL count from 14 to 15 wins out of 21. The extra win was Port Chicago on October 3, by 0.16 µS/cm against an RMSE of 2,864. This narrow change in rank came with worse overall accuracy.

## Physics

The methods use different initial states, channel sampling and representations of water. Sturgeon uses recent observations at other stations. The archived raw QUAL simulation began from an August cold start.

## Prediction

This compares historical runs with shared forcing. It does not test equal real-time information or cover all six starts.

## Decision

Retain the matched diagnostic and exclude Emmaton from the main count. Keep the public forecast claims unchanged.

## Limitations

Sturgeon 2.1.3 d4fb95ab plus the earlier guarded Delta restart (research_start.initialize, notebook manifest 84ed5c45). Use all six previous development starts in 2026, August 19, September 3, October 3 and 18 and November 2 at 08 UTC for 336 hours, November 19 at 12 UTC for 332. Use the same issue cutoff, physical clocks and eight stations excluded from the restart. Historical boundaries can be reconstructed after issue. No new real-time skill claims. Do not open the protected reserve. No production change.

These six development dates have been examined before. Apparent gains are descriptive. Sensor locations and provisional readings have uncertainty. No change was deployed.

## Reproduction

Use reproduce.md and receipts.json for the six starts and matching hashes. Recheck the saved comparisons in matched.md. Full numerical runs require the original private packages. The production runner is unnecessary.

## Record history

- 2026-12-28 · Registered before evaluating the new candidate.
- 2026-12-28 · Completed the registered checks on the research guest. Retain the matched diagnostic and exclude Emmaton from the main count. Keep the public forecast claims unchanged.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/slough-qual-window-20261228.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/slough-qual-window-20261228.json)
