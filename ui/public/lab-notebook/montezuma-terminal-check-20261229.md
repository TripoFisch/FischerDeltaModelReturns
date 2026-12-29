# Does a promising Tom Paine intake correction survive finer timing and location uncertainty?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/montezuma-terminal-check-20261229.html) · Suisun Marsh · 2026-12-29 · completed

Accounting for water already near Tom Paine’s pump reduced the average conductivity error by 10.3% at the ordinary station and 14.5% at the surveyed platform. Both gains survived a doubled numerical clock. The effect stayed local.

## Question

Can changing a fraction of the terminal salt transfer lower error without depending on a numerical clock or one interpretation of the gauge’s location?

## Method

Repeat historical transfers with twice as many tracer steps and independent contact limits. Use predeclared point locations, clock-matched controls and unchanged pump commands.

## Measured

Station and regional error, broad and day-specific regressions, site positions, single-reading sensitivity, input flux, nonnegative tracer and closure.

## Results

At the mapped exchange fraction of 0.299, the mean of five ordinary registered errors fell from 472.18 to 423.54 µS/cm. Twice as many tracer steps gave 472.20 to 423.59. The same station at its surveyed platform changed from 572.82 to 489.60 with the ordinary clock and 572.83 to 489.64 with the shorter steps. All five periods improved at both positions under both clocks.

At the two main positions, hourly subsampling and the single-reading challenge retained five improvements out of five. A +0.5% scale stress reversed the marginal October 3 gain at the registered position. All five platform gains survived the four scale stresses. Neither clock produced a loss over 5% on any lead at the main locations or the modeled 10 m and 50 m brackets around the platform and earlier stage position, including later November readings.

Exchanging only over the projected platform distance lowered the registered average to 455.14 µS/cm. Half the first-cell length gave 394.40. Neither limit produced a 5% regression among the station-location tests. The nominal length was retained for evaluation. No fraction was chosen by minimizing errors.

Treating an entire 197 m cell as the instrument gives a different result. For that position the nominal exchange improved only two primary periods and led to 15 losses over 5% under each clock. The August 19 first two days worsened by about 21%. This contradicts any claim that the average water throughout the entire cell improved reliably.

Across 233 station periods mean error fell from 433.925 to 432.882 µS/cm on the ordinary clock and from 434.352 to 433.309 on the finer one. The number beating a held reading stayed at 96 of 231. Against their own clock controls all non-target and western samples matched exactly. The 24 new runs kept original water and passed closure and nonnegativity checks. The largest relative terminal imbalance was below 1.6 × 10⁻⁸.

The global clock alone changed concentrations elsewhere by up to 22.63 µS/cm on November 19. On October 3 at Port Chicago it moved error from 2,865.02 to 2,862.63 against 2,863.56 for DSM2 QUAL. That shifted the matched win count from 14 to 15 of 21 while the matched mean error increased from 853.079 to 853.886 against 859.409. Every one of those scores was identical with and without local exchange on the same clock. The target gauge has no direct QUAL pairing.

## Physics

Conserving the exchange with the mobile cell survives finer timing, credible sampling locations and two contact lengths. The fraction is an assumption derived from the aerial extent and current grid. The image cannot measure the pump’s capture zone or the quality of water entering it.

## Prediction

This is a repeatable local gain against observations in previously inspected historical periods. It does not improve the number beating a held reading. It establishes neither a prospective 14-day gain nor a new win over another model.

## Decision

Keep the fixed mapped fraction as a research candidate only. Require an independent date, verified withdrawal and return measurements and a check under physical grid refinement before deployment. Leave the full-cell report, shared solver and numerical clock unchanged.

## Limitations

Six previously inspected development dates. The inlet length and cell length do not measure flow into the intake.

## Reproduction

Follow terminal-reproduction.md. Run tp_terminal_challenge.py CASE ARM for mzeroh, msplith, mshort and mhalf using the six unchanged inputs. Finish with tp_terminal_challenge.py score tp-finer mzeroh msplith and tp_terminal_challenge.py score tp-extent mshort mhalf.

The msplith-vs-mzeroh section isolates the local action on the doubled clock. The mzeroh-vs-mzero section isolates numerical timing. Do not compare a proposed local intervention to a different global control.

## Record history

- 2026-12-29 · Registered before inspecting the new numerical results.
- 2026-12-29 · Completed the separate timing and survey challenge on all six development histories. Retained the marginal scale change, adverse first-cell results and unrelated Port Chicago clock sensitivity.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/montezuma-terminal-check-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/montezuma-terminal-check-20261229.json)
