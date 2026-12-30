# Does retaining the air signal when it first reaches the water change the 2024 transfer result?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/heat216-changestorage-20261230.html) · Bay-Delta water temperature · 2026-12-30 · completed

Attenuating the air pulse at entry instead of by the current lead did not rescue the 2024 transfer.

## Question

Can the seasonal model store a forecast heat increment according to its reliability at entry rather than at verification?

## Method

The previous annual study found different behavior when the thermal confidence factor was applied only to the entering increment. That comparison uses the same development year, so keep it an established competing control. An atmospheric intervention and a thermal-storage intervention can interact.

## Measured

The earlier 2024 cohort contains 142 consecutive open daily starts at 08 UTC from 1 July through 19 November. The 12 gauges in two equal groups cover 533,569 matched hours spanning 22,471 station-days. There are 248,034 exact 24-hour changes in the rivers and 238,023 in the interior.

Recheck the GEFS control cycle 20 hours before every start, with 90 weather records and source modification times no later than the launch. Previous cycles supply only the three forecast points already valid 14, eight and two hours before each launch. Keep the first six forecasts unchanged until a complete week of this proxy is available.

## Results

Registered before comparing these estimates.

For the six rivers, the original entry response had 0.9650°C error in daily mean water. The persistent air version gave 1.0414°C, memory removal 1.0480°C and first-day accumulation 1.0327°C.

For the six interior sites the earlier entry response had 0.8951°C error. The three replacements gave 0.9682, 0.9726 and 0.9622°C. Day-14 error rose from 1.2509 to 1.3541°C in rivers and 1.2516 to 1.3484°C in the interior under the persistent input.

No placement cleared the paired reference tests or prevailed at any of the 14 nonoverlapping launch offsets.

## Physics

The entry rule reduces each new atmospheric dose by its forecast lead. The resulting water response retains the previous temperature memory. This version preserved a stronger original control, yet its correction still amplified error.

## Prediction

The change to forcing did not improve the earlier seasonal response when the decay accounting also changed.

## Decision

Reject transferring the altered air input to this release-time weighting. Preserve the original entry control and keep these results separate from direct solver replays.

## Limitations

No established timely water receipts, instrumental uncertainty guarantees or timing-matched competitor forecast. Keep every protected period closed.

The single-point control forecast has three daily phases. It supplies a proxy for recent temperature rather than the observed local weekly cycle used in 2026. The 2024 point-response model differs from the three-cell hydrodynamic test. Passing in either setup cannot verify the other.

The overlapping two-week runs share many verification readings. The 14 offsets select different sets of spaced launches, and these sets are dependent. Public source modification dates alone do not show when values arrived at a forecast system.

## Reproduction

Run python -IB tools/validation/heat216_change_20261230/audit_changestorage.py from the repository root to recheck the paired evidence. The reconstruction guide lists the earlier archive dependencies and replay commands.

## Record history

- 2026-12-30 · Registered the study before evaluating its new estimates at 2026-12-30T19:01:13.291458+00:00.
- 2026-12-30 · Reject transferring the altered air input to this release-time weighting. Preserve the original entry control and keep these results separate from direct solver replays. Recorded at 2026-12-30T19:10:16.798706+00:00.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/heat216-changestorage-20261230.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/heat216-changestorage-20261230.json)
