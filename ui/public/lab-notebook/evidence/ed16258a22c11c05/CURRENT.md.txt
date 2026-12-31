# Does the forecast pressure help the currents in the already-issued Bay model?

Register before computing these velocity forecasts. Use the same 06:00 UTC start, 05:00 UTC input cutoff and 14-day verification window as [the sensor seal](PLAN.md). The earlier sensor receipt identifies the available pressure routes. No current-meter readings are needed to construct predictions.

## Input and extrapolation limits

Use the 31 December 2026 01:15 UTC Sturgeon Bay release from the archived ours branch. Require the ledger receipt before cutoff and the original geometry and index digests. Its hourly depth-average current starts with a NOAA source through 1 January at 21 UTC, plus the released boundary correction. Later values use the released extension. No independently preserved unmodified forecast is available here, so a direct NOAA competition is N/A. Do not describe the derived velocity as a NOAA forecast. Separate early and extended times at the stated cutoff. Never reconstruct unavailable current values from later measurements.

## Rules

Use the same four nearest nodes, wet columns, real-time bins and section data as the [earlier pressure reconstruction](../bay_buoyant_exchange_20261231/PRESSURE.md). Check the node positions against the earlier instrument-to-node distances and the depths against the frozen archive. Run at the nominal and doubled widths. Sample the issued hourly archive at exact two-hour intervals. Preserve its transport at each 15-minute substep. Initialize all approaches with the same seven-day spin-up using only the sealed instruments' valid observed contrasts, with the last eligible contrast used at the start. Compare the issued column mean, a normalized log profile, no density pressure, holding the last contrast, weekly mean, four-tide contrast, and the contrast from separate weighted sensor forecasts.

At Martinez use the Carquinez and Benicia pair. At Southampton omit the primary Alcatraz–Richmond comparison because Alcatraz lacks coverage. Keep the Pier 17–Richmond calculation separately labeled as exploratory. Both Oakland meters use the southern regional pair as a sensitivity only. Retain the historical caveat about shelf support at Martinez and keep the side-looking instrument separate from vertical shear tests. Withhold the velocity lock if an entire band dries, time coverage is incomplete, pressure arrays differ from the original receipt, a primary measurement depth lies outside the column or calculated transport residual exceeds 10⁻⁹ m²/s.

## Verification

Use future observed east and north vectors at the same PORTS deployments. Require matching bin number, orientation and depth or horizontal range. On the two-hour clock take the exact sample or average the vectors exactly three minutes either side. Reject any wider gap. At each downward-looking instrument also check the fixed upper and lower contrast bins selected in the earlier pressure test where both are available. Keep unsupported contrasts N/A. Report per-day counts and vector root mean square errors in cm/s. Require at least nine of twelve primary targets per complete day for a daily score and fourteen eligible days for a full-horizon comparison. Report the early and extended intervals separately with at least 70% matched observations. Never use a later field to fill a gap in the sealed forecast. Retain all alternatives regardless of performance.
