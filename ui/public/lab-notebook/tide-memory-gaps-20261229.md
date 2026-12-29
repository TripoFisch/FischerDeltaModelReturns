# What changes when an older archive has readings missing from the newest one?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/tide-memory-gaps-20261229.html) · Bay and coastal interfaces · 2026-12-29 · completed

Removing 9,556 values carried from an older record did not change any full-period result that passed the primary coverage test. It mattered at sparsely reported stations.

## Question

The November 19 file lacked 9,556 readings that an older archive had at matching times. Does carrying them forward change the apparent skill?

## Method

Follow-up after the original support audit. Verify the most recent seven-day record in every 2026 period against its source digest. Replace all corresponding entries in stored history even when the more recent archive has gaps. Keep previous history before those seven days exactly. Compare a second alternative with only those seven days. Neither option fills an absent reading. Check overlap counts and list which stations lose support, separately for the strict and hourly tests.

Use exactly the earlier blend and weekly fallback with those histories. Keep every target, station and date. Compare matching samples for first five days and full period, plus weak 24-reading diagnostic and stricter 80% threshold. Inspect Port Chicago, Mallard Island and the prior five-site locations separately. As an extra test thin the dense records deliberately to every fourth quarter at each of the four clock phases, rerun the relaxed predictions and keep full target cadence.

## Measured

Identify whether carrying earlier measurements through a withdrawal reproduces a false gain or principally changes support. Require summaries on common sites, before-and-after counts and a reason for losses. No ignored or invented measurements.

Each case is one station at one launch. Evaluate mean of case RMS errors in µS/cm, the number of smaller errors and losses over 5%, with matched holding. Disaggregate by calendar and retain unsupported comparisons. No selection or retuning from the transfer outcomes. No change to the published product.

## Results

All 892 archived forecasts with usable masks reproduced before the alternative tests. Excluding older readings missing in the newest report retained the same 213 dense and 215 hourly full-window cases with 80% target coverage. The paired mean errors remained 407.60 and 405.09 µS/cm.

The 24-reading diagnostic includes 230 full-window hourly cases. Its error changed from 423.37 to 423.06. On November 19 the sparse Mallard Island record moved from 1,449.64 to 1,414.42. This difference did not qualify for the main comparison.

Retaining only seven days changed the dense full-period mean from 407.60 to 408.55. Deliberately keeping one sample per hour at each of four quarter-hour phases gave means from 400.27 to 403.31 on the 215 matching starts. Every comparison kept the original target cadence.

## Physics

A missing observation can indicate resampling, revision, transmission delay or a sensor problem. Those explanations cannot be separated with these files.

## Prediction

The recovered archive overlap is not responsible for the primary mean difference. Hourly thinning can change the fitted curve and the comparisons to a held reading.

## Decision

Keep the most recent archive alone as a sensitivity control. Require reporting metadata before treating apparent removals as valid operational history.

## Limitations

These historical archives do not identify the reason for missing readings or show their true release time. Treat every extra historical value as uncertain and retain the conservative alternative.

Use revision 51a9632a2dc45e39ad95508689fe977878f4652a. Use previously open CDEC sensor 100 station snapshots for the April 1 and September 1 launches in 2017 and 2018 as development cases. Hold the method fixed for the April 1, 2022, April 1, 2023 and September 1, 2023 CDEC launches. Earlier studies used those dates for other forecasts. The six previously examined 2026 cases are August 19, September 3, October 3, October 18, November 2 and November 19. No late spring or September 2022 cases, USGS archives, profiles, other gate or salt trials, 2025 data or new network requests. Run offline. Preserve all archives.

## Reproduction

Run quickcheck.py for the compact numerical audit, then use the linked replay guide for the complete computation. The input index records public sources and quality constraints. The guide distinguishes the commands that use public evidence alone.

## Record history

- 2026-12-29 · Registered the comparison, cases, eligibility and acceptance tests before evaluation.
- 2026-12-29 · Keep the most recent archive alone as a sensitivity control. Require reporting metadata before treating apparent removals as valid operational history.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/tide-memory-gaps-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/tide-memory-gaps-20261229.json)
