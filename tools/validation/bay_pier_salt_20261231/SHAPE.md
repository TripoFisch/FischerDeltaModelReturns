# Separate atmospheric pressure and a tide's shape from the initial reading

Register after inspecting the first comparison. Each earlier Pier 15 pressure value was flagged, and the average was close to 101.3 in the reported units. Salinity and temperature passed their own flags. No derivative depth claim is permitted. The simple four-frequency estimate beat the issued forecasts where we had recent data, but extra harmonics and the repeating change from the latest reading did worse.

## Pressure plausibility

Compare raw December 1–8 pressure with the nearest NOAA 9414290 air pressure within three minutes. Report correlation and the error if the instrument numbers were in kilopascals instead of decibars. Leave every official label and flag intact. This is a check for a possible different physical quantity. No relabeling, sensor calibration, timestamp correction or operational use is permitted. Compare the nearest-in-time pressure and air readings first without searching for a time shift.

## Two additional shape hypotheses

Use the same earlier publications, observations, lead times and numerical criteria as the first stage. Rebuild the first vectors and verify all values against their original seal before calculating these paired variants. No new data were requested for predictions.

1. **Subtract the tide and background before repeating a prior change.** Repeating the difference between two individual salinity readings can pass the measurement error at either end to the prediction. Use the original four-frequency estimate and the 25-hour mean residual correction. At each earlier lunar recurrence of the target, calculate its measured residual relative to those four harmonics. Subtract its surrounding 25-hour mean residual, requiring 12 readings over 16 hours in the complete centered interval. The whole interval must end by the prior history's last reading. Keep only readings bracketed over at most 75 minutes. Use the median of at least three supported repeats as the shape correction. Test the freshwater-weighted median on the same supported subset at Antioch as well.
2. **Tie overtides to displacement across a curved front.** A linear response to sinusoidal displacement misses curvature, yet fitting many extra constituent phases can fit noise. Let z be the original zero-mean harmonic anomaly scaled to one standard deviation, and let v be its analytic time derivative scaled the same way. Add mean-centered z squared and z times v to the original harmonic design, representing curvature and different responses to rising and falling water. Fit the two additional coefficients together with the original terms using the previous station readings. Reapply the 25-hour residual rule. Revert to the ordinary harmonic fit if either variation or the extra rank is absent.

Use the same past station range and count any clipping. Score the two shape methods together against the untouched control, and also score constrained overtides on all supported original points. Keep incomplete clocks, issues and failures visible. No claim of independent validation on these repeated dates.
