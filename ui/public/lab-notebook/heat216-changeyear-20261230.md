# Does serial weather memory transfer to a separate year of measured water?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/heat216-changeyear-20261230.html) · Bay-Delta water temperature · 2026-12-30 · completed

The daily persistence adjustment worsened the earlier year's temperature forecasts in the rivers and the interior.

## Question

Can a daily version of the new weather method help the open 2024 seasonal thermometer forecast?

## Method

The 2026 reconstruction has seven dates, three weather cells and observed air history. The earlier archive supports a different daily model at 12 gauges. It has no corresponding measured week. A week assembled from archived early weather forecasts can test the persistence idea only if every value was valid and published before each water launch.

## Measured

The earlier 2024 cohort contains 142 consecutive open daily starts at 08 UTC from 1 July through 19 November. The 12 gauges in two equal groups cover 533,569 matched hours spanning 22,471 station-days. There are 248,034 exact 24-hour changes in the rivers and 238,023 in the interior.

Recheck the GEFS control cycle 20 hours before every start, with 90 weather records and source modification times no later than the launch. Previous cycles supply only the three forecast points already valid 14, eight and two hours before each launch. Keep the first six forecasts unchanged until a complete week of this proxy is available.

## Results

Registered before comparing these estimates.

With whole-day water means, river error rose from 0.9764 to 1.0354°C against 1.4552°C from holding. Interior error rose from 0.9093 to 0.9642°C against 1.2821°C from holding.

River day-14 error rose from 1.2582 to 1.3263°C and interior error from 1.2690 to 1.3295°C. The hourly change over 24 hours worsened from 0.4327 to 0.4361°C and from 0.3236 to 0.3263°C, respectively.

Removing memory altogether gave daily errors of 1.0401 and 0.9672°C. Starting to accumulate air changes immediately gave 1.0295 and 0.9603°C. No tested variant beat direct air at any of the 14 launch offsets or improved the whole-period error at any gauge.

## Physics

The local air cycle reconstructed from older forecast phases cannot recover all the information in local atmospheric history. A lagged departure from that proxy can alter the average forcing as well as its timing.

## Prediction

The added daily-memory rule reduced accuracy versus the existing direct GEFS response across both groups. The earlier seasonal estimates still beat constant water temperature.

## Decision

Reject replacing the direct GEFS input in this setting. Test whether discounting on entry or retaining the issued mean can isolate the loss.

## Limitations

No established timely water receipts, instrumental uncertainty guarantees or timing-matched competitor forecast. Keep every protected period closed.

The single-point control forecast has three daily phases. It supplies a proxy for recent temperature rather than the observed local weekly cycle used in 2026. The 2024 point-response model differs from the three-cell hydrodynamic test. Passing in either setup cannot verify the other.

The overlapping two-week runs share many verification readings. The 14 offsets select different sets of spaced launches, and these sets are dependent. Public source modification dates alone do not show when values arrived at a forecast system.

## Reproduction

Run python -IB tools/validation/heat216_change_20261230/audit_changeyear.py from the repository root to recheck the paired evidence. The reconstruction guide lists the earlier archive dependencies and replay commands.

## Record history

- 2026-12-30 · Registered the study before evaluating its new estimates at 2026-12-30T19:00:45.276938+00:00.
- 2026-12-30 · Reject replacing the direct GEFS input in this setting. Test whether discounting on entry or retaining the issued mean can isolate the loss. Recorded at 2026-12-30T19:10:16.749130+00:00.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/heat216-changeyear-20261230.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/heat216-changeyear-20261230.json)
