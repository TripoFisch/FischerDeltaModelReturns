# Could the previous issued forecast identify a persistent river bias?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/freeport-bias-memory-20261229.html) · Bay-Delta water pathways · 2026-12-29 · completed

An earlier forecast error was a poor guide to the next one.

## Question

A slow deviation in the forecast flow may persist through the next cycle. Does a correction inferred only from up to five days of the prior issued forecast improve the next one?

## Method

Acquire one earlier deterministic CNRFC file per launch with reference 5 days before the selected file. Compare the previous 4 fully observed daily averaged residuals to a zero-bias control. Carry their median with an e-folding time of 48 or 120 h after launch, ramping in using the current join. A third correction requires four consistent signs. Use no native targets for fitting outside the past. Score against the existing single-product handoff at both gauges.

## Measured

Require 80% shared 15-minute targets per band. Evaluate each forecast independently at the same point, with the same issue, target and horizon as its references. Compare centered and instantaneous discharge separately. Retain whole, days 1–2, 3–5, 6–10, 11–14 and day 14, native product window and extended window. Require lower paired mean and median, non-worse late days and no case more than 5% worse than the current reconstruction by week. Check leave-one-issue-out, ±15 minute sensitivity, excluded targets and bias. Require a second independent window before promotion.

## Results

Twelve Freeport starts had usable earlier issues. Carrying the error for 48 hours raised mean error from 89.81 to 90.43 m³/s. The 120-hour and sign-consistency rules reached 92.78 and 92.83. Each of the longer choices had three losses above 5%.

The same treatments at Verona raised the mean from 76.55 to 77.18, 78.97 and 78.83 m³/s. Eight, eight and six of 19 starts improved.

## Physics

The forecast error can change sign or scale after a revision to inflow and weather.

## Prediction

No correction lowered the mean and met the station guards.

## Decision

Reject these memory rules.

## Limitations

2026 UTC 12:00 source files already collected for Freeport and adjacent basins every 15 days Jan 8–Oct 20. Launch 24 hours after product reference time, allowing its first day to elapse. USGS discharge at 11447650 and 11425500, provisional/approved only. Require file modification by launch and no later measurements. Historical availability by measurement time only, records could be revised. No access to protected dates. No site can be substituted for a missing product. Earlier Freeport outcomes informed hypotheses. This is research only.

## Reproduction

Use the study guide and pinned inputs. Preserve the case clocks, station exclusions and earlier controls. Recreate intermediate arrays in separate private scratch.

## Record history

- 2026-12-29 · Registered the method and acceptance tests before looking at its results.
- 2026-12-29 · Recorded the results and the decision. No deployed settings changed.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/freeport-bias-memory-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/freeport-bias-memory-20261229.json)
