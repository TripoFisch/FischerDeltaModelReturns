# Can the California gauge reader detect an empty success without flooding the service?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/delta-cdec-empty-20261230.html) · Bay-Delta water pathways · 2026-12-30 · completed

In an offline replay the California reader recovered 419 observations from three later responses and preserved the original samples. A fully cached station generated no extra call. The trial cannot tell us whether a live service will recover after five seconds.

## Question

Can one delayed retry recover observations that temporarily return no records, without filling real gaps or damaging earlier measurements?

## Method

Repeat the exact June URLs against recorded responses. Seed two earlier observations from each screened later response to simulate an overlapping request. Compare the unchanged reader, a single conditional retry, and the same retry with a check for already complete local coverage.

A valid but empty array may trigger one delayed call when matching prior readings and a missing timestamp coexist. The two latest records must be on the expected reporting clock within the requested period. Limit extra reservations to one per process in 120 seconds. Disable ordinary network retries on the additional standard HTTP call.

## Measured

Count recovered readings and extra calls. Compare values and qualifiers with the later screened reply. Test no-overlap, cadence, wrong-unit and mistaken-series cases, unsuccessful retries, normal revisions, concurrency, repeat chunks and existing observations.

## Results

In the earlier public inventory, 53 of 94 identical requests returned an empty list followed by a populated list. The other 41 were unchanged. These related requests do not estimate an outage rate.

With the original reader and an empty response, the simulated cache retained its earlier observations and added none. The new reader recovered 187 additional Martinez levels, 186 Lisbon flows and 46 New Hogan releases. Each used one extra call in its own simulated polling cycle.

Both available daily pump observations were already cached. The first candidate still made a request. The final check avoided it. A Delta Cross Channel short response contained 49 missing markers and supplied no valid starting samples.

All 83 targeted checks passed, including 25 adapter-specific cases in the new file. Existing network, fetch and store tests remain unchanged.

## Physics

This experiment checks recovery of actual measurements and introduces no synthetic water values or changes to transport.

## Prediction

No forecast skill was measured.

## Decision

Keep the bounded California-specific recovery locally, with no shared HTTP change or deployment. Require a separate operational audit before claiming live gains.

## Limitations

The archive replay is conditional on receiving the later payload. It does not show how often service recovers within five seconds. There is no retry for new, irregular or fully cached periods or for partial answers.

The budget is per Python process. The 15-second socket timeout on the optional standard request does not bound total transfer time. The regional store lacks duration metadata, so an inferred clock can miss a real outage.

## Reproduction

Run the fixture command in cdec-replay.md. With the frozen agency responses, run adapter_replay.py and compare after.json. The control hash, intermediate result and final hash are preserved.

## Record history

- 2026-12-30 · Registered the operational follow-up after observing transient empty CDEC responses in the earlier-water inventory, before evaluating a change.
- 2026-12-30 · Ran the unchanged adapter, tested the conditional retry and added a complete-coverage check when the first candidate spent an unnecessary daily request. Confirmed the same recovered observations and retained all previous samples.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/delta-cdec-empty-20261230.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/delta-cdec-empty-20261230.json)
