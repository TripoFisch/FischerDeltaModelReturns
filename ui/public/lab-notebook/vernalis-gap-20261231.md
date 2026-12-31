# Can missing adjacent readings conceal large changes at a gauge?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/vernalis-gap-20261231.html) · Forecast scoring · 2026-12-31 · completed

A missing hour hid the December 16 Vernalis excursion from the strict screen. Flow rose 540.57 m³/s and returned exactly to the earlier value 15 minutes later. Two other readings merited review across 16 sites.

## Question

What do the recorded times on either side of Vernalis’s largest error and other Bay discharge records show when their nearest quarter hours are missing?

## Method

Before inspecting the measurements around the target, we registered a second test using the actual adjacent times. We allowed gaps of up to six hours on either side. We required the change to exceed both a fifth of the preceding daily level and twelve times the preceding typical adjacent change, with a minimum of 0.1 m³/s.

We applied the same test to all 15 non-Delta discharge gauges in the prior Bay cohort and to Vernalis. We checked coincident stage and other readings where available. A synthetic test exercised a delayed sample, a sustained rise, a missing side and an excessive gap.

## Measured

Incoming and following intervals, absolute changes with their recorded units, counts across sensors and periods, and discharge-score sensitivity in m³/s.

## Results

Three of 45,877 recorded values met the retrospective screen. Two were at Vernalis and one at Cache Creek at Rumsey. Each station lacked one following value at the study boundary. Rumsey’s 0.255 m³/s excursion was much smaller than either Vernalis event.

At 15:45 UTC on December 16, the prior Vernalis sample was 60 minutes old. Discharge jumped 540.57 m³/s and local stage rose 4.651 m. Both returned exactly at 16:00. Changes at the three upstream gauges were all under 0.03 m³/s at the same time. The nearby stage and other monitoring records had no exact independent target to confirm the event.

Both Vernalis times together were represented 16 times across 14-day forecasts. Keeping them yielded 18.218 m³/s for the two-tributary route and 15.503 for holding. Omitting them diagnostically gave 9.553 and 2.933. The first-day result was still worse than holding after the sensitivity check, 1.215 against 0.989.

## Physics

The matching jump in stage and discharge at one gauge is consistent with shared instrumentation. Differences in travel time make simultaneous upstream changes a weak check. These data alone cannot distinguish a local event, rating change or instrument problem.

## Prediction

Use the trace as a review flag and preserve the unfiltered outcomes. This procedure needs the next observation, so it cannot initialize a real-time prediction.

## Decision

Keep the original scores and the transfer rejection. Seek independent station quality and revision records before reconsidering any target.

## Limitations

Every threshold is a screening convention. The screen can miss real anomalies or flag a valid short release. The archive contains no independent measurement of the precise event at the downstream site.

## Reproduction

Add vernalis_trace_20261231 and this directory to the Vernalis transfer Python imports. Run test_gap.py and then gap_scan.py with the frozen family.jsonl, vernalis_trace_20261231/stress.csv, private Vernalis trajectories, observation database and a new output directory.

## Record history

- 2026-12-31 · Registered the protocol before opening new results.
- 2026-12-31 · Keep the original scores and the transfer rejection. Seek independent station quality and revision records before reconsidering any target.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/vernalis-gap-20261231.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/vernalis-gap-20261231.json)
