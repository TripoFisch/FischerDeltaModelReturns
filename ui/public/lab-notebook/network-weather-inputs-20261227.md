# Does rain reach the tidal rivers?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/network-weather-inputs-20261227.html) · River budgets and transport · 2026-12-27 · completed

Six rivers had zero inflow for all 192 forecast times even though the rainfall model had calculated discharge for those sites.

## Question

Why did the Golden Horn receive zero water, and which other catchments have the same problem?

## Method

Trace all catchment inputs through the real collection and simulation code. Compare recorded driver availability to one issued inflow file per affected region without examining forecast outcomes.

## Measured

Routed runoff, rainfall, forecast support, units, history, model assumptions, 24 hours before issue and up to 48 hours after issue.

## Results

Six rivers had zero inflow for all 192 forecast times even though the rainfall model had calculated discharge for those sites.

One Golden Horn and five Venice sites asked for a precipitation series the adapter did not store. The configured base flow also had a different name from the one read by the model.

Two additional Rhine–Meuse tributaries showed the same dry-flow warning. Their reference gauge is on a different river.

## Physics

The weather adapter routes rainfall to discharge. The tidal network requested raw precipitation and found none.

## Prediction

No forecast accuracy, fish response, last-reading or competitor result can be inferred from this test.

## Decision

Test the six routed inputs once at their existing junctions. Hold the two Dutch proxy sites for separate evidence.

## Limitations

The store was sampled later than the issued files. The snapshot cannot reconstruct the exact inputs available at a past issue.

An issued model node is not a gauge measurement.

## Reproduction

Use the attached field report for commands, revision, data requirements and cutoffs. Recompute derived results from the saved receipts. Original driver records stay outside the repository.

## Record history

- 2026-12-27 · 27 December 2026 UTC. Question and comparison registered before reviewing the new catchment driver results.
- 2026-12-27 · Results checked on 27 December UTC. Test the six routed inputs once at their existing junctions. Hold the two Dutch proxy sites for separate evidence.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/network-weather-inputs-20261227.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/network-weather-inputs-20261227.json)
