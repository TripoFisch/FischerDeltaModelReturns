# How often do the pre-issue samples agree on a need for more or less salt?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/delta-ec-hourly-consensus-20261228.html) · Delta salinity · 2026-12-28 · completed

Agreement across most of a tide preserved more nominal wins but made a smaller change.

## Question

Variance-based gains can be very sensitive to a few highly discordant hours. There may be no common offset even in a channel with a large average discrepancy.

## Method

Compute a discrepancy with the existing instrument allowance for each observed hour of the prior 25 relative to the guarded corrected model. With the same overall sign required, retain the common signed part of the original daily discrepancy and the central 50, 68 or 80 percent interval of the hourly discrepancies. Preserve paired time masks and use the surviving parcel mean response. Keep each choice uniform across the region.

## Measured

Use the joint physical, seven-window, excluded and two-horizon gates in delta-moving-water-weights, including more wins versus holding. No station exceptions.

## Results

The central 50%, 68% and 80% hourly rules reduced mean relative error by 0.272%, 0.238% and 0.219% respectively.

All three won 16 of 21 full matched comparisons and 97 against holding. The largest individual increases fell from 3.09% to 2.34% and 2.07%.

## Physics

Hourly averaging prevents a change in reporting frequency from dominating the estimate. The intervals represent the range of prior offsets and are not statistical confidence intervals.

## Prediction

All three passed the nominal screens. The same six developmental starts remain in use.

## Decision

Carry all three into the paired instrument screen.

## Limitations

Sturgeon 2.1.3 d4fb95ab plus the earlier guarded Delta restart (research_start.initialize, notebook manifest 8d4000f2). Use all six previous development starts in 2026, August 19, September 3, October 3 and 18 and November 2 at 08 UTC for 336 hours, November 19 at 12 UTC for 332. Use the same issue cutoff, physical clocks and eight stations excluded from the restart. Historical boundaries can be reconstructed after issue. No new real-time skill claims. Do not open the protected reserve. No production change.

These development windows have been examined before. Sensor locations and provisional readings carry uncertainty. Historical forcing can include reconstructed values. No change was deployed.

## Reproduction

Use reproduce.md and receipts.json for run order and input hashes. See matched.md for station support. Full hydraulic and transport reruns need the original private packages.

## Record history

- 2026-12-28 · Registered before evaluating the new candidate.
- 2026-12-29 · Closed the record after the research guest checks. Carry all three into the paired instrument screen.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/delta-ec-hourly-consensus-20261228.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/delta-ec-hourly-consensus-20261228.json)
