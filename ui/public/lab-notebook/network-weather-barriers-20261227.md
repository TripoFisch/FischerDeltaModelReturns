# Why did the Venice barrier sequence change?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/network-weather-barriers-20261227.html) · Whole-system quality assessment · 2026-12-27 · completed

Chioggia reopened with the lagoon still above its closing threshold. With freshwater it closed again three minutes later.

## Question

Did routing freshwater change a real lagoon operation or only the model’s threshold timing?

## Method

Replay both inputs at every native step, trace close and reopen decisions and look for independently documented operations on 20 December.

## Measured

Gate thresholds, trigger levels, flow direction implied by the heads, count and timing of operations, exact reproduction and source support.

## Results

Chioggia reopened with the lagoon still above its closing threshold. With freshwater it closed again three minutes later.

On 20 December, the routed simulation reopened Chioggia at 06:54 UTC. At 06:57 the modelled Punta Salute level was 1.0556 m against the 1.05 m trigger.

The Venice Lagoon Authority recorded one operation for all three inlets that morning. The simulation produced eight rapid repeat closures across the window before routing and nine afterward.

## Physics

The controller can reopen on a change in the water-level difference across the barrier while its original closing signal remains active.

## Prediction

No forecast accuracy, fish response, last-reading or competitor result can be inferred from this test.

## Decision

Keep the five Venice routes out of production. Test whether requiring the trigger to clear reduces repeat closures.

## Limitations

The authority supplies closure durations. The exact timing of individual movements remains unknown.

The affected day was in warm-up and informed this diagnosis.

## Reproduction

Use the attached field report for commands, revision, data requirements and cutoffs. Recompute derived results from the saved receipts. Original driver records stay outside the repository.

## Record history

- 2026-12-27 · 27 December 2026 UTC. Question and comparison registered before reviewing the new catchment driver results.
- 2026-12-27 · Results checked on 27 December UTC. Keep the five Venice routes out of production. Test whether requiring the trigger to clear reduces repeat closures.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/network-weather-barriers-20261227.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/network-weather-barriers-20261227.json)
