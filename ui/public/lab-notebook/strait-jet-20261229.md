# Can a remote water-level wave predict a channel current?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/strait-jet-20261229.html) · Bay and coastal interfaces · 2026-12-29 · completed

Earlier stage information at two gauges improves measured currents without reading future water levels.

## Question

Do stage gradients and storage in a corresponding branch supply better velocity timing than repeating constituents from a short local meter record?

## Method

Construct a stage-driven current proxy on the 2022 nodally modulated broad water tide with Mf and MSf. Martinez uses the Martinez and Port Chicago pair. Southampton Shoal uses San Francisco and Richmond. Oakland Outer and Inner Harbor use San Francisco and Alameda. The gradients are tide differences in a fixed orientation. A constant absorbs each datum separation.

First estimate two current components by linear regression on both predicted stages and their centered rates of change. The second path adds the squared difference and the product of the stage sum with its rate of change as indicators of cross-sectional asymmetry. The third projects those predicted rates and differences off the resolvable recent current harmonics, retaining the independent component only, then adds that component to the extension. Stage curves use only the fixed 2022 astronomical reconstruction. No observed levels after the launch set any candidate. A response is estimated separately for each meter on the same 35 prior days.

## Measured

Use the four active PORTS stations s06010, s08010, s09010 and s10010, historical hourly subsamples of the native six-minute clock. Keep bin 16 at side-looking Martinez and bin 4 at all three downward-looking meters. Report a second depth panel at bin 2 for each downward-looking meter. No direct current score at prediction-only Golden Gate. Compare only at exactly matched timestamps. Query NOAA’s speed/direction series at the same minute, convert centimetres per second and bearings to true east and north and compare vector RMSE, vector MAE, along-flood bias and wrong-direction fractions above 0.1 m/s measured along-axis. Report meter-clock changes. Use a strict vertical comparison only where station, predicted depth within half a bin and current deployment match. Keep other cases diagnostic.

Launch at 09 UTC every third day from September 6 to October 17, 2023 then separately May 7 to December 15, 2024. Use 35 days ending at least one hour before issue, the prior 72 hours for offset, 60% valid historical hours and at least 36 recent measurements. No other deployment can supply history. Each target hour contains the native reading in (h−1,h] exactly. No interpolation. Report every missing arm, require 70% of observation hours for each comparison, and repeat with a five-hour input delay. Give stations equal weight. The development record is short and has outages. Test whole 14 days, first 48 hours, week two and day 14 with a 15-day subset and 1% relative RMSE improvement requirement in the whole and week two, no increase in first 48 hours or final day, no >5% site loss and improvement on spaced and late-input starts. Hold, zero, and NOAA published current predictions remain references. No external win across stations where the site or depth condition fails. State incomplete coverage and do not infer a current forecast for unmeasured sections.

Report ill-conditioned and unsupported inversions. Require any improvement also against the frozen broader current fit before recommending a velocity transfer test.

## Results

Combining a local current fit with the two reconstructed stage records and their rates reduces 14-day vector error from 15.11 to 12.05 cm/s and from 15.21 to 13.34 cm/s.

The stage-only rate and asymmetry variants give 16.20 and 14.80 cm/s in 2024. The mixed method clears both internal comparisons.

In 2024 two matched primary depths show 13.25 cm/s against NOAA’s 16.10. Three matched second depths give 13.30 versus 15.81 cm/s. The five comparisons represent three meters.

## Physics

The same level can occur while filling and draining. Spatial level differences and derivatives carry useful timing information at a point meter.

## Prediction

These are fitted point velocities. No total channel flow or velocity at a non-measuring prediction point follows from them.

## Decision

Retain the mixed reconstruction for independent testing. Require physical depth matches for NOAA comparisons.

## Limitations

This diagnoses local motion with tide rates, not a depth-resolved discharge budget. A shore gauge gradient is an approximate driver. A slowing current may turn through a different bearing than its flood-axis projection.

Historical measurements can have been revised. First receipt is unverified. No deployment.

## Reproduction

Rebuild the station inputs and paired reports using the linked reproduction guide. The input receipt identifies every source response. Review the registered comparison rules before interpreting results.

## Record history

- 2026-12-29 · Registered hypotheses, calendar and acceptance rules before the calculation.
- 2026-12-29 · Retain the mixed reconstruction for independent testing. Require physical depth matches for NOAA comparisons.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/strait-jet-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/strait-jet-20261229.json)
