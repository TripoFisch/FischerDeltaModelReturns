# Does the start of the outlook lose a recent change in river temperature?

Registered December 27 UTC at `280a3d8a70ca86bfc3253cc2f10c9665e46719f2`.
The [first weather calculation](heating.md) reduced average error
in every band relative to the same equation with no air departure.
It missed day 1 by more than simply holding. The 25 complete
April–December starts, temperature errors and category mistakes
are already known. Treat all new results here as **exploratory**.
Freeze one correction before inspecting its errors. No selection
of season, day, station or method on these 25 forecasts.

The original heat budget treats three days of history as the
current state. Model the extra near-term change using two facts
available at forecast time. One is the most recent reading. The
other is the change from that same hour a day earlier. Use
[the same version cutoffs](memory.md), the same 2015–21 years
and the same two assumed delays. If the corresponding prior hour
is absent or modified after issue, set the trend term to zero and
record its absence. Do not drop the start.

## Estimate the starting correction in earlier years

For training, use the original daily starts January 5 through
December 17 within each year for quarters two through four. Use
only the other six training years to calculate the seasonal cycle
for each example. Require the frozen cutoffs for version availability
by January 1, 2026 as before, and the same 20 measured hours for
a daily mean. No 2026 values or forecast weather used in this fit.

For each lead, quarter of origin and delay separately, compute a
water-only forecast with the registered zero-air heat budget. Estimate
a correction to that forecast from two differences.

* Multiply the difference between holding and the zero-air daily
  prediction by a weight between zero and one. This allows the data
  to say how much to trust the most recent reading.
* Add a fraction of the signed 24-hour change, capped at a single
  day of continuation, with weight between zero and one.

Minimize squared error jointly within those bounds, with no constant
term. Check the internal solution, all four edges and their endpoints.
Require at least 100 examples across five years for every fit. If
support fails, stop. Preserve the fitted weights and support.

## Test the same starts

Freeze the correction for 2026 and apply it in two ways. Compare
the corrected zero-air budget directly to holding, and repeat with
the original forecast air contribution multiplied by the complement
of the holding weight. Thus any weight on holding also reduces the
exposure to the air term. Keep the fixed-memory control, last reading
and original weather estimates unchanged. Report both calculations.
Only the corrected weather model is an advancement candidate.

Require all 25 complete starts, all days and both delays. Report
quarter and day results, bias, signed middle 80% of errors, spread by
start and category counts as in the [weather test](heating.md).
Require at least 5% lower RMSE than holding in days 1–3, 4–7 and
8–14. Require a 5% gain over the previous weather calculation on
day 1 and days 1–3, and no band more than 5% worse than that trial.
No individual lead or quarter-band may worsen over holding by more
than 5%. Require no more category errors than holding or the
original weather calculation in any band and narrower week-two
spread than holding. For a weather benefit require lower RMSE than
the corrected zero-air model in at least two bands including week two.
A complete pass supports a separately registered forward test only.
Do not change the issued forecast or fishing advice. Holding and the
regional weather model are separate. No agency head-to-head.
