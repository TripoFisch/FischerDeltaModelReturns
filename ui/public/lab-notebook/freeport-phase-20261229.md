# Is the tide being counted twice at the start of a river forecast?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/freeport-phase-20261229.html) · Bay-Delta water pathways · 2026-12-29 · completed

A different handoff did little to correct Freeport point flow.

## Question

The forecast gives a river trend while an instantaneous measurement can catch a tidal swing. Would a tide-averaged handoff avoid turning that swing into a one-day river pulse?

## Method

Compare the existing 24-hour taper from launch discharge, a straight splice and a transfer of the preceding 25-hour average of observation minus forecast. Also test a 48-hour taper and measured trend from a least-squares fit of a linear trend plus daily and semidiurnal solar and lunar terms over the prior seven days. Keep every other calculation identical. Check Freeport and Verona.

## Measured

Require 80% shared 15-minute targets per band. Evaluate each forecast independently at the same point, with the same issue, target and horizon as its references. Compare centered and instantaneous discharge separately. Retain whole, days 1–2, 3–5, 6–10, 11–14 and day 14, native product window and extended window. Require lower paired mean and median, non-worse late days and no case more than 5% worse than the current reconstruction by week. Check leave-one-issue-out, ±15 minute sensitivity, excluded targets and bias. Require a second independent window before promotion.

## Results

On 13 issues the 24-hour launch offset averaged 99.26 m³/s over 14 days. The straight join, prior-day offset, two-day taper and fitted trend gave 99.40, 99.38, 99.34 and 99.42 respectively.

On 19 Verona issues the standard error was 76.55 m³/s and each alternative averaged 76.56 to 76.68. Coverage and effects by lead, including centered targets, are retained separately.

## Physics

Removing the tidal offset at launch affects too few hours to explain oscillatory residuals throughout the forecast.

## Prediction

The alternatives do not improve the full-period mean at either meter.

## Decision

Keep the ordinary handoff.

## Limitations

2026 UTC 12:00 source files already collected for Freeport and adjacent basins every 15 days Jan 8–Oct 20. Launch 24 hours after product reference time, allowing its first day to elapse. USGS discharge at 11447650 and 11425500, provisional/approved only. Require file modification by launch and no later measurements. Historical availability by measurement time only, records could be revised. No access to protected dates. No site can be substituted for a missing product. Earlier Freeport outcomes informed hypotheses. This is research only.

## Reproduction

Use the study guide and pinned inputs. Preserve the case clocks, station exclusions and earlier controls. Recreate intermediate arrays in separate private scratch.

## Record history

- 2026-12-29 · Registered the method and acceptance tests before looking at its results.
- 2026-12-29 · Recorded the results and the decision. No deployed settings changed.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/freeport-phase-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/freeport-phase-20261229.json)
