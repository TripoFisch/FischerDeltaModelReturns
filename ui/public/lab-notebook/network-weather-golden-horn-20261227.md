# Does the Golden Horn get one river in both storms and dry weather?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/network-weather-golden-horn-20261227.html) · River budgets and transport · 2026-12-27 · completed

The Golden Horn received one weather-driven inflow under the shipped settings. All 9,360 earlier steps matched the supplied runoff, including a peak of 36.38 m³/s.

## Question

Can we repair the Golden Horn independently of the Venice barrier problem, including runs without a fresh weather forecast?

## Method

Check the shipped route in the frozen paired replay and an earlier flow-only test. Remove forecasts partly and completely, introduce missing history and protect the join from overlap.

## Measured

Flow clock, sole routing, volume, peak, dry flow, explanatory notes, gap handling, unchanged levels and salt checks.

## Results

The Golden Horn received one weather-driven inflow under the shipped settings. All 9,360 earlier steps matched the supplied runoff, including a peak of 36.38 m³/s.

The complete paired simulation reproduced exactly. With 12 forecast hours the driver reported a 36-hour hold. With no forecast it reported a 48-hour hold.

Missing runoff history and a 96-hour gap both failed visibly. A later reading and an overlapping forecast could not overwrite the join.

## Physics

This connects the existing rainfall calculation once, at the river mouth. The tidal solver no longer tries to calculate runoff a second time.

## Prediction

The river flow is modelled. The peak test used constant synthetic sea levels and measured only delivery of the input to the network.

## Decision

Retain the Golden Horn correction alone for release checks. Preserve the Venice and Rhine–Meuse settings and all issued files.

## Limitations

No independent river gauge was available to verify the weather-based flow. Independent tide and habitat observations are still needed.

## Reproduction

Use the attached field report for commands, revision, data requirements and cutoffs. Recompute derived results from the saved receipts. Original driver records stay outside the repository.

## Record history

- 2026-12-27 · 27 December 2026 UTC. Question and comparison registered before reviewing the new catchment driver results.
- 2026-12-27 · Results checked on 27 December UTC. Retain the Golden Horn correction alone for release checks. Preserve the Venice and Rhine–Meuse settings and all issued files.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/network-weather-golden-horn-20261227.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/network-weather-golden-horn-20261227.json)
