# Can the recent current meter history carry the next tide?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/strait-meter-20261229.html) · Bay and coastal interfaces · 2026-12-29 · completed

A wider set of tidal constituents reduces current-vector error at the available meters.

## Question

How well can the existing extension predict the vector current near a pier or channel from its own recent history?

## Method

At each meter use the Bay extension’s 35-day resolvable tidal basis, no wind or outflow, on the valid clock. Fit east and north separately. The control carries the 72-hour mean velocity residual with 12-hour decay. One alternative applies UTide’s exact astronomical corrections to these same constituents. A second fits all UTide automatic constituents with Rayleigh separation one over 35 days and periods between 2.5 and 40 hours. A third persists the most recent 25-hour residual with 12-hour decay instead of 72 hours using that broader fit.

Supplement the previously chosen bin 4 by the same second bin at every downward-looking meter, to seek exact vertical support at Oakland Outer Harbor where bin 4 differs by almost a metre. Never substitute this alternative in the primary panel.

## Measured

Use the four active PORTS stations s06010, s08010, s09010 and s10010, historical hourly subsamples of the native six-minute clock. Keep bin 16 at side-looking Martinez and bin 4 at all three downward-looking meters. Report a second depth panel at bin 2 for each downward-looking meter. No direct current score at prediction-only Golden Gate. Compare only at exactly matched timestamps. Query NOAA’s speed/direction series at the same minute, convert centimetres per second and bearings to true east and north and compare vector RMSE, vector MAE, along-flood bias and wrong-direction fractions above 0.1 m/s measured along-axis. Report meter-clock changes. Use a strict vertical comparison only where station, predicted depth within half a bin and current deployment match. Keep other cases diagnostic.

Launch at 09 UTC every third day from September 6 to October 17, 2023 then separately May 7 to December 15, 2024. Use 35 days ending at least one hour before issue, the prior 72 hours for offset, 60% valid historical hours and at least 36 recent measurements. No other deployment can supply history. Each target hour contains the native reading in (h−1,h] exactly. No interpolation. Report every missing arm, require 70% of observation hours for each comparison, and repeat with a five-hour input delay. Give stations equal weight. The development record is short and has outages. Test whole 14 days, first 48 hours, week two and day 14 with a 15-day subset and 1% relative RMSE improvement requirement in the whole and week two, no increase in first 48 hours or final day, no >5% site loss and improvement on spaced and late-input starts. Hold, zero, and NOAA published current predictions remain references. No external win across stations where the site or depth condition fails. State incomplete coverage and do not infer a current forecast for unmeasured sections.

## Results

In development, two primary meters support 14-day comparisons. The mean vector RMSE falls from 15.11 to 13.15 cm/s. In the later year four meters support the test, with a reduction from 15.21 to 14.23 cm/s.

A shorter residual memory yields 13.15 and 14.22 cm/s. Astronomical adjustment on the original frequency set gives 15.11 and 15.22 cm/s.

## Physics

The comparison keeps both horizontal velocity components. Timing and direction affect this error even at the same scalar speed.

## Prediction

The broader fit clears the internal checks in both years. Fewer deployment depths support an external comparison.

## Decision

Preserve the broader fit as a current baseline for the stage-transfer trial.

## Limitations

Single-bin measurements represent a sampling volume. Apparent disagreement with a current forecast may reflect changing bin coverage, not velocity error. The provider’s current harmonic series may have been revised using part of these observations.

Historical measurements can have been revised. First receipt is unverified. No deployment.

## Reproduction

Rebuild the station inputs and paired reports using the linked reproduction guide. The input receipt identifies every source response. Review the registered comparison rules before interpreting results.

## Record history

- 2026-12-29 · Registered hypotheses, calendar and acceptance rules before the calculation.
- 2026-12-29 · Preserve the broader fit as a current baseline for the stage-transfer trial.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/strait-meter-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/strait-meter-20261229.json)
