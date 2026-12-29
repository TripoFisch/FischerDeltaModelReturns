# Can the upstream station test how often a fast decline is safe?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/freeport-offseason-20261229.html) · Bay-Delta water pathways · 2026-12-29 · completed

A bounded slope helped on the early Verona dates and lost some later seasons.

## Question

Freeport was absent from seven early CNRFC files. Can nearby Verona challenge the extension choices during wet weather using its own forecasts and measurements?

## Method

Apply all fixed Freeport single-product extensions without fitting at USGS Verona with CNRFC VONC1 in the same 20 files. Use the same measurement clock, launch cutoff and lead rules. Score the first seven separately and all months. If a short antecedent gap blocks an issue, add a separate 80% coverage check without bridging a gap longer than an hour.

## Measured

Require 80% shared 15-minute targets per band. Evaluate each forecast independently at the same point, with the same issue, target and horizon as its references. Compare centered and instantaneous discharge separately. Retain whole, days 1–2, 3–5, 6–10, 11–14 and day 14, native product window and extended window. Require lower paired mean and median, non-worse late days and no case more than 5% worse than the current reconstruction by week. Check leave-one-issue-out, ±15 minute sensitivity, excluded targets and bias. Require a second independent window before promotion.

## Results

Nineteen of 20 issues were scorable. During the first seven the slope rule lowered average days 11–14 error from 176.63 to 167.09 m³/s. Four improved, with no loss above 5%. Day 14 changed from 183.61 to 169.62 m³/s.

Over all 19 the same rule lowered overall error from 76.55 to 75.86 m³/s. Only nine improved and two exceeded the 5% limit. Both fixed recession rules increased error to 103.37 and 93.73 m³/s.

## Physics

Recent river slopes can contain information about continuing flood drainage. They are not dependable at a reservoir transition.

## Prediction

Short gaps needed interpolation. The experiment quantifies the station's own hydrograph with no direct substitution for missing Freeport issues.

## Decision

Reject a transferable end-slope adjustment.

## Limitations

2026 UTC 12:00 source files already collected for Freeport and adjacent basins every 15 days Jan 8–Oct 20. Launch 24 hours after product reference time, allowing its first day to elapse. USGS discharge at 11447650 and 11425500, provisional/approved only. Require file modification by launch and no later measurements. Historical availability by measurement time only, records could be revised. No access to protected dates. No site can be substituted for a missing product. Earlier Freeport outcomes informed hypotheses. This is research only.

## Reproduction

Use the study guide and pinned inputs. Preserve the case clocks, station exclusions and earlier controls. Recreate intermediate arrays in separate private scratch.

## Record history

- 2026-12-29 · Registered the method and acceptance tests before looking at its results.
- 2026-12-29 · Recorded the results and the decision. No deployed settings changed.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/freeport-offseason-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/freeport-offseason-20261229.json)
