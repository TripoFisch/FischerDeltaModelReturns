# Which part of the level wave matters to a current meter?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/strait-crossflow-20261229.html) · Bay and coastal interfaces · 2026-12-29 · completed

Asymmetric transfer produces the lowest primary current errors but does not consistently beat the simpler method at both depths.

## Question

Does the tide carried across a channel still improve a current once its short-record harmonics resolve overtides?

## Method

In the 2023 development sample, adding level and filling rates to the ordinary current harmonics improved both supported stations. Test the same residualized terms over the wider 35-day current basis. Two physically distinct checks will test whether information is hydrographic. The first uses only the harmonic gradient and the rate of the sum, corresponding to pressure and area filling. The second augments the gradient and rates with nonlinear terms for area variation and stronger flow in one direction. Preserve the same 12-hour velocity relaxation and observed history.

Use a more radical depth check at every downward-looking station with simultaneous bins 2 and 4. Fit the mixed level-plus-ordinary predictor of their average current. Fit the difference by only the five principal tidal constituents M2, S2, N2, O1 and K1 plus a mean shear. Fit each component separately on their common 35-day history. Reverse the decomposition and compare at each exact bin and time. Report the reduced common coverage. Do not substitute one bin for the other.

## Measured

Use the four active PORTS stations s06010, s08010, s09010 and s10010, historical hourly subsamples of the native six-minute clock. Keep bin 16 at side-looking Martinez and bin 4 at all three downward-looking meters. Report a second depth panel at bin 2 for each downward-looking meter. No direct current score at prediction-only Golden Gate. Compare only at exactly matched timestamps. Query NOAA’s speed/direction series at the same minute, convert centimetres per second and bearings to true east and north and compare vector RMSE, vector MAE, along-flood bias and wrong-direction fractions above 0.1 m/s measured along-axis. Report meter-clock changes. Use a strict vertical comparison only where station, predicted depth within half a bin and current deployment match. Keep other cases diagnostic.

Launch at 09 UTC every third day from September 6 to October 17, 2023 then separately May 7 to December 15, 2024. Use 35 days ending at least one hour before issue, the prior 72 hours for offset, 60% valid historical hours and at least 36 recent measurements. No other deployment can supply history. Each target hour contains the native reading in (h−1,h] exactly. No interpolation. Report every missing arm, require 70% of observation hours for each comparison, and repeat with a five-hour input delay. Give stations equal weight. The development record is short and has outages. Test whole 14 days, first 48 hours, week two and day 14 with a 15-day subset and 1% relative RMSE improvement requirement in the whole and week two, no increase in first 48 hours or final day, no >5% site loss and improvement on spaced and late-input starts. Hold, zero, and NOAA published current predictions remain references. No external win across stations where the site or depth condition fails. State incomplete coverage and do not infer a current forecast for unmeasured sections.

Require a gain over the already studied mixed ordinary current with matching observations. For two depths require that both improve in both years at the stations where both pass the coverage rule. With fewer than two such sites in transfer defer any recommendation.

## Results

In the primary bins, quadratic asymmetry gives 11.31 cm/s in 2023 and 12.90 cm/s in 2024 over 14 days. The mixed reference gives 12.05 and 13.34 cm/s.

The wider mixed fit gives 11.83 and 13.05 cm/s. Pressure and area rates give 12.67 and 13.43 cm/s. The paired shear test improves on the original control but misses the mixed comparison.

## Physics

Different flood and ebb paths can create asymmetry. A fit to a few depths cannot identify the complete three-dimensional field.

## Prediction

The quadratic arm misses at least one extra comparison against the primary mixed method in development or at the second depth.

## Decision

Retain the simpler mixed method as the leading research candidate.

## Limitations

Velocity shear can change with freshwater flow and weather. Two discrete samples cannot represent an entire profile. A shared component is an assumption to test.

Historical measurements can have been revised. First receipt is unverified. No deployment.

## Reproduction

Rebuild the station inputs and paired reports using the linked reproduction guide. The input receipt identifies every source response. Review the registered comparison rules before interpreting results.

## Record history

- 2026-12-29 · Registered hypotheses, calendar and acceptance rules before the calculation.
- 2026-12-29 · Retain the simpler mixed method as the leading research candidate.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/strait-crossflow-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/strait-crossflow-20261229.json)
