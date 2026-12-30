# Can a temporary inventory correction preserve the delivered water?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/budget216-inventory-20261230.html) · Bay-Delta freshwater budgets · 2026-12-30 · completed

Shifting delivery temporarily when upstream and local changes agreed improved short-delay results. It failed the earlier-start and stale-input checks against fixed travel.

## Question

Can a phase estimate guide delivery from the in-transit freshwater inventory without changing the total 14-day water volume?

## Method

On the same seven open starts and six ages, rebuild the original pre-issue fixed routing ledger. Compare its current filtered change since the held mean with the phase-derived update using the same prior clock.

Test a half residual timing shift, a full inventory shift and a gated agreement version requiring both estimates to move water in the same direction. Apply the change to raw flow before filtering. Keep starting and terminal water inventory exact.

## Measured

Require volume closure, finite nonnegative inventory and flow, supported gates against the earlier hold and independent safeguards versus the unchanged fixed-arrival estimate.

## Results

At the nominal lag the agreement check acted on four of seven dates. The full estimate improved over holding on all seven first days and six full periods.

Without November 19, the earlier fixed estimate scored 6.38 m³/s on first days at three-hour lag. Directional timing worsened this to 11.86.

All timing interventions kept absolute net raw water changes under 0.000001 m³. Centered-filter edge differences are accounted for separately.

## Physics

Water already in transit sets a finite budget. All timing changes returned the original final inventory. The largest temporary displacement was 4.14 million m³.

## Prediction

At a one-hour reporting lag, agreement-based timing lowered first-day Freeport RMSE from 29.72 to 22.40 m³/s against fixed travel. Full-period RMSE moved from 63.42 to 63.36.

## Decision

Retain the original control and reject the broad timing change. Separate the support requirement for a fixed route from a calibration requirement in a new test.

## Limitations

A plausible travel inventory is not bathymetric evidence of storage capacity. The clocks use artificial reporting delays and preserve earlier storm leverage.

Earlier fixed-path fallbacks at long lags are deliberately preserved. This is a conservative diagnostic, with no measured cross-section providing a new capacity.

## Reproduction

Follow the offline reproduction guide. Run the synthetic checks, rerun the analysis on the trusted archives and compare the resulting aggregate files exactly.

## Record history

- 2026-12-30 · Registered before evaluation at 19:00 UTC.
- 2026-12-30 · Closed at 19:05 UTC. Retain the original control and reject the broad timing change. Separate the support requirement for a fixed route from a calibration requirement in a new test.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/budget216-inventory-20261230.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/budget216-inventory-20261230.json)
