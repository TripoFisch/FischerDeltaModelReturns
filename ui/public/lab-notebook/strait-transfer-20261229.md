# Will the tide and current gains hold on a later year?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/strait-transfer-20261229.html) · Bay and coastal interfaces · 2026-12-29 · completed

The locked tide and current methods improved on their isolated controls in a later year. Some rival and day-14 comparisons still favor NOAA.

## Question

Does the frozen set of level and current methods still improve when the year, weather and instruments change?

## Method

Lock all acquisition, station, observation, coverage, prediction, and scoring scripts and the earlier plans by hash before opening any 2024 measured targets. Confirm previous 2023 scores are reproducible. The November 28 SFBOFS schema, coordinates, issue times and metadata have been inspected. No 2024 forecast field or measured velocity or stage was used in the design. This is an independent transfer of these gauge analyses, with no inference of a previously untouched year for other work.

Preserve all earlier requirements. Water primary is the nodally corrected 56-constituent tide plus 72-hour offset. Secondary is that tide plus the four-family and weather drift corrections. The matched NOAA raw tide and our equal-offset diagnostic remain distinct. Apply the earlier carrier, pressure, storage, astronomy, pulse, synthesis and two-hour rules. Current primary is the ordinary engine’s current harmonics plus the independently estimated stage and derivative terms. Secondary is the broader tidal basis plus level and rate terms with asymmetry. Report all arms on shared panels. Keep the sparse meter development record and unsupported depths explicit.

Before viewing transfer scores, allow mechanical repairs only to make missing coverage visible or preserve identified units, depth metadata and native clocks. Record any repair and replay both years. Do not change the prediction formulas or select another model from 2024.

## Measured

Use UTC origin 09, one launch every 72 h from 2 April to 17 October 2023 for development, then the identically scheduled transfer from 2 April to 15 December 2024. Also include every November 1–December 15 launch at 09 UTC in a separate matched-cycle panel on transfer. Targets are hours 1 to 336. Require at least 20 of the last 25, 58 of the last 72, and 85% of 59 days of valid historical readings. No observation more recent than one hour before issue. Ignore flagged observations in the main results. Record sensitivity to finite flagged targets and to a five-hour input delay. No information from the published tide enters our calculation.

Control is the repository Bay extension’s tidal fit at each gauge on the 2022 calendar, omitting flow and wind in every arm, plus the stage residual averaged over the preceding 72 hours. This isolates extension physics. It is not a rerun of the production SFBOFS field or a calibrated forecast of runoff. Also show the unadjusted harmonic fit, holding the last reading, and published CO-OPS predictions on the same clock, location and local MLLW datum. All candidates use the same fixed observation mask and previous cutoffs. No assumed cross-station equality of MLLW.

Score paired RMSE in metres, MAE, signed bias, per-day results and errors over hours 1–48, 49–168, 169–336 and 313–336. Use equal stations. Record adverse site changes, sparse support, within-launch de-meaned tide RMSE and signed range error separately. Require 90% of times per station per band. A candidate may be recommended only after an improvement in both years by at least 1% in whole and second-week station-mean RMSE, no worse first 48 hours or last day, no station worse than 5% in any band, positive overall change on 15-day spaced launches, plus no loss of overall gain under delayed inputs and on all finite target readings. Report dependence on any one station, observed variability across launches and any loss to the published tide. No replacement or live release. Decline a competitor win unless the matched error is smaller, and distinguish a relative RMS reduction from absolute error. Overlap and shared sensors limit significance.

Use the four active PORTS stations s06010, s08010, s09010 and s10010, historical hourly subsamples of the native six-minute clock. Keep bin 16 at side-looking Martinez and bin 4 at all three downward-looking meters. Report a second depth panel at bin 2 for each downward-looking meter. No direct current score at prediction-only Golden Gate. Compare only at exactly matched timestamps. Query NOAA’s speed/direction series at the same minute, convert centimetres per second and bearings to true east and north and compare vector RMSE, vector MAE, along-flood bias and wrong-direction fractions above 0.1 m/s measured along-axis. Report meter-clock changes. Use a strict vertical comparison only where station, predicted depth within half a bin and current deployment match. Keep other cases diagnostic.

Launch at 09 UTC every third day from September 6 to October 17, 2023 then separately May 7 to December 15, 2024. Use 35 days ending at least one hour before issue, the prior 72 hours for offset, 60% valid historical hours and at least 36 recent measurements. No other deployment can supply history. Each target hour contains the native reading in (h−1,h] exactly. No interpolation. Report every missing arm, require 70% of observation hours for each comparison, and repeat with a five-hour input delay. Give stations equal weight. The development record is short and has outages. Test whole 14 days, first 48 hours, week two and day 14 with a 15-day subset and 1% relative RMSE improvement requirement in the whole and week two, no increase in first 48 hours or final day, no >5% site loss and improvement on spaced and late-input starts. Hold, zero, and NOAA published current predictions remain references. No external win across stations where the site or depth condition fails. State incomplete coverage and do not infer a current forecast for unmeasured sections.

Apply the separate archived-forecast shape comparison and handoff plans as written. Compare deltas in physical units, show any station where the conclusion changes on five-hour latency or alternate depths, and preserve inconvenient and absent results. A positive test warrants further modeling, without a live promotion.

## Results

All seven gauges improve against the 15-term level control, lowering average 14-day error from 9.68 to 7.04 cm. NOAA’s published tide gives 7.69 cm. Adjusting NOAA by its own recent mean yields 7.15 cm and leaves four wins out of seven.

On day 14 NOAA’s published tide has 6.82 cm error against 7.67 cm for the primary method. In the separate dated SFBOFS comparison the 48-hour centered split is four wins to three.

The mixed current method lowers 15.21 to 13.34 cm/s. Only five bin comparisons across three locations meet the depth and clock criteria. All favor the candidate.

## Physics

The lock covers 12 scripts, 15 plans and 14 development outputs. Centred water levels and point current velocities answer distinct physical questions.

## Prediction

This is a historical replay of proposed components against measured gauges, including a short matched forecast archive. It does not establish live system performance.

## Decision

Preserve the two primary candidates for independent operational replay. Withhold changes to the live system.

## Limitations

The registered gauge baseline isolates the extension, with no exogenous forecasts. An improvement cannot establish coupled field performance or biological benefit.

Historical measurements can have been revised. First receipt is unverified. No deployment.

## Reproduction

Rebuild the station inputs and paired reports using the linked reproduction guide. The input receipt identifies every source response. Review the registered comparison rules before interpreting results.

## Record history

- 2026-12-29 · Registered hypotheses, calendar and acceptance rules before the calculation.
- 2026-12-29 · Preserve the two primary candidates for independent operational replay. Withhold changes to the live system.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/strait-transfer-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/strait-transfer-20261229.json)
