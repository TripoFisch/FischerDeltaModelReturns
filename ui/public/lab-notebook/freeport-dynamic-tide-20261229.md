# Can the river forecast also predict the oscillation a flow meter actually sees?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/freeport-dynamic-tide-20261229.html) · Bay-Delta water pathways · 2026-12-29 · completed

Reconstructing the local tide helped every Freeport start, with almost no transferable benefit at Verona.

## Question

Can an issue-only astronomical reconstruction bridge the gap between the slowly varying inflow and a tidally reversing point record?

## Method

On each launch estimate daily and half-daily solar and lunar components from a trailing 21-day series of departures from fully supported centered 25-hour observations. Remove the unavailable final half-day. Try a phase-resolved residual at fixed amplitude, an alternative attenuated by an exponential over 7 days, and one scaled by the square root of recent flow over predicted flow bounded between one half and two. Use prior 7-day estimates for the January launch lacking a full window and as a separate all-month sensitivity. Repeat at Verona. Output for measurement comparison only. Do not add this oscillation as a second tide to the solver.

## Measured

Require 80% shared 15-minute targets per band. Evaluate each forecast independently at the same point, with the same issue, target and horizon as its references. Compare centered and instantaneous discharge separately. Retain whole, days 1–2, 3–5, 6–10, 11–14 and day 14, native product window and extended window. Require lower paired mean and median, non-worse late days and no case more than 5% worse than the current reconstruction by week. Check leave-one-issue-out, ±15 minute sensitivity, excluded targets and bias. Require a second independent window before promotion.

## Results

With 21 days of prior data the fixed and flow-scaled amplitudes cut mean 14-day point error from 99.26 to 69.45 and 69.14 m³/s. Holding the gauge gave 130.14 m³/s. Both helped all 13 whole forecasts. Decaying the wave gave 81.86 m³/s. A seven-day fit at fixed amplitude gave 71.51 m³/s.

A 48-hour score could still regress by over 40%. On 16 supported Verona starts, the unadjusted reference and the two 21-day tidal alternatives all averaged about 85.00 m³/s and a start exceeded the regression guard.

## Physics

Instantaneous discharge retains a local tide missing from a daily river-flow background. A comparable contribution may be absent at another station.

## Prediction

The result supports a local point forecast experiment at Freeport. It does not validate adding flow to the tide-resolving network.

## Decision

Take the local reconstruction to alternate cutoffs and issues. Keep physical boundaries unchanged.

## Limitations

2026 UTC 12:00 source files already collected for Freeport and adjacent basins every 15 days Jan 8–Oct 20. Launch 24 hours after product reference time, allowing its first day to elapse. USGS discharge at 11447650 and 11425500, provisional/approved only. Require file modification by launch and no later measurements. Historical availability by measurement time only, records could be revised. No access to protected dates. No site can be substituted for a missing product. Earlier Freeport outcomes informed hypotheses. This is research only.

## Reproduction

Use the study guide and pinned inputs. Preserve the case clocks, station exclusions and earlier controls. Recreate intermediate arrays in separate private scratch.

## Record history

- 2026-12-29 · Registered the method and acceptance tests before looking at its results.
- 2026-12-29 · Recorded the results and the decision. No deployed settings changed.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/freeport-dynamic-tide-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/freeport-dynamic-tide-20261229.json)
