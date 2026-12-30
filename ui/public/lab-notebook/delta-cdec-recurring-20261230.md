# Can a scheduled gauge update recognize a temporarily empty response?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/delta-cdec-recurring-20261230.html) · Bay-Delta water pathways · 2026-12-30 · completed

Established single-site polls start just after the latest observation, so the empty-page check cannot find its two required readings. Reading two earlier ticks locally recovered all 33 missing samples in isolated trials, but took a shared retry away from three other stations.

## Question

Does a narrow read of local boundary ticks permit safe recovery without moving the request start or spending more than the existing retry cap?

## Method

Use the unmodified hourly fetch planner and in-memory synthetic gauges. Compare regular pages, empty successes followed by later observations, outages and repeated requests. Include established single-site and grouped requests, with hourly, quarter-hourly and daily series.

Compare the existing reader with a private subclass checking only the two preceding reporting ticks in the local store after an empty success. Require a consecutive aligned pair and a due next sample. Keep the HTTP URL and write interval unchanged. Supply at most one earlier local tick as spike context.

Also test waiting a full additional reporting period to avoid probes just after a scheduled reading. Exercise the shared cooldown with simultaneous outages.

## Measured

Report calls, recovered values, unsupported spikes, repeated failures, old qualifiers and receipt times. Keep ordinary freshness, ordinary revisions, batch membership and original query dates. Require no retry on a complete feed or stale, misaligned or unconfirmed context. Limit additional requests to the existing process budget.

Do not change defaults on synthetic support alone if competition for the shared reservation can suppress existing recovery. Document any counterexample and the next check.

## Results

The planner starts a river, station or Delta input request one second after the last observation in an established series. The grouped map request retains one hour of overlap, enough for the hourly and quarter-hour series in this test. Daily sites lacked a second reading inside that hour.

Across eight separate queues the current reader recovered 45 of 78 available readings in 10 requests. Both local variants recovered 78 in 16 requests. All 12,172 old observations retained their original values, flags and write times on retry. The ordinary response gave all versions 78 readings and the same 15 revisions.

With a spike substituted at each of 14 series, the candidates rejected all 14 and retained 64 readings. Complete, stale, misaligned and unconfirmed series generated no additional request.

When an hourly gauge and a three-site batch shared one reservation, the candidates recovered three observations instead of nine. Across 90 scenarios the immediate approach lost readings at previously supported sites in three cases. Waiting an additional interval still lost readings in two.

## Physics

This test preserves the existing sensor conversions and spike threshold. It changes the reporting times available as local context in the fixture.

## Prediction

No field data or forecasts entered these comparisons. The outcomes measure retrieval and screening only.

## Decision

Reject both immediate recovery variants for recurring use. Test a check at the end of the ordinary queue in a separate experiment. The shared adapter and scheduler are unchanged.

## Limitations

Invented June 2026 gauge records and simulated polling clocks only. No private, field or held-out data. No service or forecast skill inference.

The successful retry assumes that the source supplies the later page. An old gap behind the newest timestamp is still outside the ordinary request.

## Reproduction

At this revision, run the three offline commands and byte comparisons in the study guide. The summary records the hashes of the adapter, planner, store and test drivers.

## Record history

- 2026-12-30 · Registered the recurring-window control, two local timing variants, spike and request-cost checks and competing-host queue before observing synthetic outcomes.
- 2026-12-30 · Reproduced the empty incremental window and both successful isolated recoveries. Rejected the two immediate variants when a shared cooldown displaced the grouped request.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/delta-cdec-recurring-20261230.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/delta-cdec-recurring-20261230.json)
