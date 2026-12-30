# Can a delayed gauge check preserve the batch already entitled to retry?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/delta-cdec-queue-20261230.html) · Bay-Delta water pathways · 2026-12-30 · completed

Waiting until the end of the queue preserved every existing batch recovery in 156 synthetic scenarios. During a day-long outage at one gauge, the extra attempts doubled the number of calls without adding a reading.

## Question

Can the regular requests reserve their existing retry first, while a later single additional request makes progress on a genuinely late incremental feed?

## Method

Use the same synthetic pages, original adapter and recurring queue. Keep all ordinary jobs in their existing order. Remember eligible empty requests locally. After the regular jobs, recheck the reporting evidence and the process limit and try at most one original URL.

Compare first eligible and widest eligible request selection. Exercise nested and concurrent outages, mixed day and hour groups, new versus overdue series, partial replies and a complete failed cycle. Keep all previously supported batch recoveries in the same simulated slot.

## Measured

Never split an original group or widen the HTTP query. Preserve normal writes, prior receipt times on retries, spike checks, ordinary freshness and the existing process reservation. Report extra attempts on failures, displaced probes, and the incremental value for singles and batches separately.

A wider default requires evidence about repeated real cycles, competing feeds and costs. Keep this an offline scheduling diagnostic even if all synthetic checks pass.

## Results

With both the hourly river gauge and the hourly batch initially empty, both deferred approaches preserved nine batch observations. Immediate recovery got three at the individual gauge. When the map group replied immediately, both deferred approaches also recovered the three river observations.

Across 156 scenarios neither deferred rule displaced a reading accepted by the current reader. The immediate grace variant lost accepted readings at one or more sites in six cases. In one case the total stayed at nine but all measured sites changed.

When the two competing requests were newly eligible, choosing the three daily sites yielded nine readings. Taking the first request supplied three at an hourly gauge or twelve at a quarter-hourly gauge. Station count does not determine the number or forecasting value of new readings.

In 24 independent hourly launches with an unchanged outage, one gauge cost 24 calls under the current policy and 48 under either proposed ordering. Alongside an eligible hourly batch all readers made 72 calls. No version recovered data during the sustained outage.

## Physics

Both orderings keep the original sensor thresholds, per-site identities and ordinary request windows. Neither creates measurements.

## Prediction

No field data or forecasts entered these comparisons. The outcomes measure retrieval and screening only.

## Decision

Keep the deferred ordering as a diagnostic only. Before a recurring change, test a retry budget that survives separate hourly processes and measure response recovery under real service timing. No runner changes were made.

## Limitations

Synthetic June 2026 records only. One process per case, one frozen reservation interval, a mocked service and clocks. No external or held-out observations.

The clock was fixed within each request queue. A real queue can span multiple reservation intervals. The 24 repeated independent polls used the same initial records and complete absence of replies as a stress case.

## Reproduction

At this revision, run the three offline commands and byte comparisons in the study guide. The summary records the hashes of the adapter, planner, store and test drivers.

## Record history

- 2026-12-30 · Registered two deferred orderings after an immediate single-site retry displaced three stations in the preceding synthetic trial.
- 2026-12-30 · After the first 143 cases preserved existing batch priority, registered a faster competing gauge and a full day of unsuccessful hourly polls before measuring the tradeoff.
- 2026-12-30 · Both deferred checks preserved all original site support. A wider group lost three readings versus the faster gauge, and repeated unsuccessful launches doubled the calls on a single feed. Retained the results as diagnostics only.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/delta-cdec-queue-20261230.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/delta-cdec-queue-20261230.json)
