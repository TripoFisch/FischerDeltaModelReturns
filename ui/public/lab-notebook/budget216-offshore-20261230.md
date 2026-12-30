# Can a first forecast warn when the offshore field never arrived?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/budget216-offshore-20261230.html) · Forecast data integrity · 2026-12-30 · completed

On first publication, missing offshore coverage can go unnoticed while the river forecast is healthy. An isolated producer check raised the map's missing-offshore warning in eight of eight synthetic cases, compared with one of eight before.

## Question

Can we make missing configured marine coverage explicit from the first publication while keeping deliberate skips and healthy regions unchanged?

## Method

Trace the local producer and consumer contract. Use synthetic data only, with no live provider or archived cache calls.

Exercise the original and a separate candidate on the same fresh synthetic scenarios. Keep all changes out of operating source files.

## Measured

Compare index status, step or linked reach visibility, successful and skipped cases, freshwater availability and warning safety.

## Results

Five standard first-publication cases with no ocean field appeared healthy before the change. Two others had a generic warning. The interrupted command with exit 124 already had the correct offshore warning.

All eight healthy or intentionally skipped control cases remained healthy. Both stale-link scenarios retained their linked UTC times. Ordinary fetch failure was preserved.

The missing warning cleared on the next successful cycle and stayed clear on a fresh hold. The first index remained unchanged.

The nonstandard reach ID shelf produced a named index problem but only generic UI text. The current offshore message depends on the sea ID.

## Physics

These tests cover the availability of a linked forecast. No ocean current, gauge accuracy or physical flow improvement was evaluated.

## Prediction

All 20 synthetic controls retained their original river files, reach times, runner return codes and recorded step outcomes. Offshore metadata and provider outcomes were simulated.

## Decision

Recommend a producer coverage check for review. Keep genuine failed-step records and identify missing configured links explicitly. This experiment changed no operational code.

## Limitations

This checks public forecast bookkeeping. It cannot verify external availability, numerical ocean skill or real production recovery.

An empty published directory is covered. Corrupt existing metadata and the numerical quality of a published ocean product were not tested. The map status function ran in Node without a browser.

## Reproduction

Use the recorded source and offline guide. Run the synthetic cycle controls with Node and the native river extension. Reproduce results.json byte for byte. No real station archive is required.

## Record history

- 2026-12-30 · Registered before evaluation at 19:24 UTC.
- 2026-12-30 · Closed at 19:32 UTC. Recommend a producer coverage check for review. Keep genuine failed-step records and identify missing configured links explicitly. This experiment changed no operational code.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/budget216-offshore-20261230.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/budget216-offshore-20261230.json)
