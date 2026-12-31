# Does separating weather from tide height help forecasts through the Delta?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/watershed-delta-pressure-tide-20261231.html) · Delta forcing and atmospheric pressure · 2026-12-31 · completed

Air pressure helped on day one at all four gauges, but the 14-day Martinez and Port Chicago errors increased. A four-week fit improved the known November case and lost across all four earlier comparisons.

## Question

Can a longer fit, a slowly changing background level or a physical pressure adjustment reduce the error that enters at Martinez?

## Method

Use the official 15-minute NOAA Martinez-Amorco Pier astronomical predictions on MLLW and the historical CDEC MRZ event levels on NAVD88. Verify the archived NOAA overlap against the historical records and reproduce the November 19 issued boundary to 0.0001 ft. Keep the seven-day tide fit, shift, scale, fitted offset and first-day blend as control. Neither site is a substitute for the other.

Freeze 16 nonoverlapping fourteen-day tests from January 1 2026 12:00 UTC every fourteen days through August 13. Freeze the six previously examined starts separately as challenges. Use measurement timestamps no later than each nominal cutoff, including current pressure, with no future meteorology or gauge values. Treat all retrieved data as retrospective. This is a new comparison on unused starts, not a claim of advance data delivery.

At three additional gauges, Port Chicago 9415144, Richmond 9414863 and San Francisco 9414290, apply the same rules with each gauge’s own tide, pressure and levels. Reject flagged or duplicate data, absent values and 12-hour plateaus. NOAA six-minute measured stages enter the quarter-hour input by interpolation from valid neighbors within the cutoff. Score raw coincident measurements at half hours there. Require 80% of hours in both lookbacks and evaluation, and no stale last value. Report each station separately.

Arm one repeats the same registration and 24-hour blend on 28 days. Arm two retains the seven-day tide shape but changes the background offset. Start with the average residual over the last 25 hours, decay toward the 28-day residual mean over 48 hours and fade out the instantaneous discrepancy over the original first day. Arm three removes the estimated mean inverse-barometer level from the seven-day fitted tide and adds the current inverse-barometer level decaying over 48 hours. Ramp that difference in over the control blend. Use 28-day mean air pressure, water density 1025 kg/m³ and gravity 9.80665 m/s². No fitted weather coefficients.

Measure paired raw and mean-removed stage RMS, signed bias and phase over the entire interval, the first day and days 8 through 14. Also retain persistence. Report all arms without tuning. A candidate for fresh prospective testing needs at least 12 complete early starts at each gauge, lower mean 14-day RMS at Martinez and at least two of the other sites, a majority of Martinez starts improved and no greater than 5% first-day damage there. Keep challenge results entirely separate.

Independently of the primary screen, run all supported November 19 alternatives through the original hydraulics with identical warmup and other forcings, verifying continuity and phase at six sites and Sugar Cut flow. The previously observed upper bound is context only. Competitor results require common forcing. Do not infer forecast wins from this error attribution.

Source inspection before scoring found that the general extension helper defaults to a zero lower limit even for signed stages. Preserve that limit in the Martinez reconstruction. In each companion-gauge comparison evaluate all arms on signed levels, since MLLW levels may be negative. Also report a separate signed-versus-clipped control at every station. Check the effect of a constant vertical reference shift independently. Tie pressure tests only to issues with supported pressure. Keep site and start counts for each method.

## Measured

Whole, first-day and late stage error by station, transfer away from Martinez, flow and phase consequences on the known November 19 case.

## Results

Archived NOAA predictions agreed at all 4,704 historical overlap times. The November 19 boundary matched to 0.000001 ft. Every trial reproduced exactly after all later observed levels and pressures were removed from its inputs.

At Martinez the mean 14-day error over 16 earlier starts was 9.17 cm using the original fit, 9.54 cm using four weeks, 9.31 cm using a returning background and 66.46 cm using the last reading. The four-week fit lost at all four gauges.

On 15 matched Martinez starts, using air pressure lowered first-day error from 7.54 to 7.30 cm and raised full error from 8.80 to 8.82 cm. First-day errors fell at Port Chicago, Richmond and San Francisco as well. Only Richmond and San Francisco improved through two weeks.

On the November 19 challenge the four-week fit reduced six-gauge mean stage RMS from 1.041 to 0.842 ft and Sugar Cut flow RMS from 201.43 to 179.14 cubic feet per second. The earlier comparison rules it out as a general replacement.

None of 29,552 Martinez stages would be clipped at zero. Applying the same zero floor to the MLLW reference at San Francisco would have raised first-day error by 21.6%. A change of reference shifted the synthetic clipped tide by a metre and left the signed tide unchanged.

## Physics

An astronomical tide leaves a varying background due to weather, river flow and local storage. A week of unusual pressure can enter the fitted offset and then persist for fourteen days. Under hydrostatic equilibrium, raising air pressure by one hectopascal lowers sea level by about one centimetre. Estuary circulation, wind and short storms can violate that approximation.

## Prediction

The seven-day tide adjustment at Martinez may carry short-lived weather too far forward. A longer fit or a gradual return of the background level toward its four-week value should reduce long-lead bias. Pressure alone may help during a storm but will not predict the next storm.

## Decision

Retain the original seven-day tide fit. Test actual archived weather forecasts separately. Keep the signed-stage issue documented for portability. No operational change.

## Limitations

An inverse barometer describes a static column. The proposed decay is a sensitivity assumption. Atmospheric pressure is not wind or surge. Freshly downloaded astronomical predictions can incorporate later harmonics. Historical sensor fetch times may preclude a prospective claim.

## Reproduction

Use the linked scripts and original source receipts. Keep November 19 separate from the 16 earlier starts and never substitute live or revised values silently.

## Record history

- 2026-12-31 · Registered fixed dates, three physical alternatives, pressure formula, comparison and downstream checks before collecting new NOAA data or scoring the earlier starts.
- 2026-12-31 · Recorded the stage-floor diagnostic after reading the runner and raw pressure flags. No test scores had been computed. The pressure instrument had incomplete records early in December 2025.
- 2026-12-31 · Archived 118 marine responses, locked 86 supported site issues, checked observation cutoffs, compared earlier starts and replayed all three November treatments before retaining the control.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/watershed-delta-pressure-tide-20261231.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/watershed-delta-pressure-tide-20261231.json)
