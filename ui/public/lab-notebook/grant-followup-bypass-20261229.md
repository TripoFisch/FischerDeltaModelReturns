# Can upstream and northern gauges fill the intake gap?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/grant-followup-bypass-20261229.html) · Grant Line Canal operations and flow direction · 2026-12-29 · completed

A smaller network recovered all twelve tests, but its one-hour gain reversed in November 2026.

## Question

The Delta-Mendota site has no July 2026 observations and the three-month fit failed. Does a fixed smaller network retain a useful signal?

## Method

Keep each scored month, target and split. Remove the Delta-Mendota requirement from every baseline. Compare a synchronized reconstruction using lagged Bacon Island with adding Byron only, Middle River only, or both and hour-scale differences. Compare historical lead estimates using local autoregression, adding just Bacon and Byron, adding Bacon and Middle River, and all three. Repeat both clock stresses and the 15 and 60 minute leads with the same reporting embargoes. Report strict turn counts as well as the original 90-minute comparison.

## Measured

Keep the previous support and no-regression rules. No interpolation and no substitution for an absent reference. Explicitly separate these new matched comparisons from the unavailable full-network tests. Require lower flow error without added missed or false turns against local autoregression and holding in both 2026 months and an earlier year at both leads. No admission to the model.

## Results

Adding Bacon Island, Middle River and Byron to local history lowered average monthly error from 22.05 to 18.48 m³/s at 15 minutes and from 46.08 to 31.01 at one hour. The three-station extension beat local history in eleven of twelve at each lead. Only two and three blocks respectively passed the combined error and turn criteria.

For the hour-ahead comparison, July 2026 improved from 54.46 to 37.61 m³/s but November worsened from 48.99 to 59.73. Leaving any one month out gave overall gains of 14.30–17.42 m³/s. The simultaneous paired reconstruction adding both extra gauges and their changes also lost in November, 57.53 versus 82.26.

Holding a 75-minute-old observation gave zero misses and zero false turns under a 90-minute tolerance in November. Tightening to 15 minutes produced 57 of each. A reader failed before producing scores because it received the auxiliary clock column. A separately sealed wrapper kept the water-only reader and forecast clock separate.

## Physics

A moving tidal signal is useful at short leads. The timing score can credit observations made after the turn because its matching window is wider than the lead.

## Prediction

The smaller network is promising for magnitude but unreliable on transitions. No comparison here demonstrates two-week or external forecast skill.

## Decision

Keep the current model. Test near-intake operations and a stricter timing score on independent dates.

## Limitations

The previous Grant Line Canal trial on channel 213 missed 210 of 515 observed reversals. Keep every original signed turn. No production changes, no 2025 or protected periods, no new gauge requests by this study. Use prior public agency documents and existing local archived discharge only. Public references are checked at study time for provenance. Historical dates of actual operations cannot drive a forecast unless the instruction was recorded before issue.

The source time may precede the original delivery time. Revisions and incomplete observations limit interpretation. Exact gate records were unavailable. These are archived diagnostics with no date-matched issued competitor.

## Reproduction

See reproduce.md and the source hashes. The numerical checks used preserved USGS responses. Run report.py on the saved tables for the monthly contrasts.

## Record history

- 2026-12-29 · Registered the question and criteria before inspecting the new results.
- 2026-12-29 · Recorded the historical evidence, comparisons and decision. No production setting changed.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/grant-followup-bypass-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/grant-followup-bypass-20261229.json)
