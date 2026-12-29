# A source check before propagating a temperature change

## Observation times

Use 96 issue dates from August 3 to November 6, each at 08 UTC on the fixed clock. Each temperature is the mean of the preceding 24 hourly slots with at least 18 present. Pair the held mean with the last reading in the final three slots and compare on common valid support. Use hourly samples of the hatchery event records. Keep missing flags, quality flags, duplicate checks and any changed values at matching times from earlier archives. The source archives cannot establish delivery times.

Repeat with the alternative civil clock and, separately, with the last hour withheld. Compare complete unflagged verification days as a separate check. Inspect the measured difference between two adjacent complete unflagged three-day windows at September 1 and ten days either side. This timing check takes place after prediction and cannot date a gate operation. The earliest 2021 flow data can limit when the physical method is available.

## Heat movement

Hold the last daily mean or last hourly thermometer reading separately. Compare the published centre on each day, an abrupt change by the scheduled difference and a limited ramp ending on the nominal date. The ramp removes only heat still above that day's interpolated centre and no more than the scheduled cooling. Check one, three and seven days. A further alternative only moves the initial water toward the nearest allowed edge if it leaves the prescribed band. The raw published centre at ORF and FRA is called **objective**. The **target** alternative uses the change needed to move the initial ORF reading to that centre.

At FRA propagate each inlet change with the [initial flow and assumed river area](../bay_riffle_reach_20261229/methods.md), holding projected air temperature steady. A sensitivity also applies the astronomical change in absorbed clear-sky energy.

At FTA pass the direct part down that channel and use the [prior mixed-volume transfer](../bay_riffle_downstream_20261229/methods.md) for the remaining flow. Use initial branch flow, volume and mixing fractions throughout. Require the sum to match total flow within 10%, an Afterbay share of at least 20% and valid initial conditions. Unsupported changes stay at zero. Transfer half the increment to FOW and GRL. This ignores later discharge changes and downstream weather. There is no defensible way to substitute observed future air or measured future flows for these forecasts.

## Scoring

Report temperature root mean square error, mean absolute error, bias and equal-date root mean square error. Compare overlapping pairs separately from seven disjoint launches and from the 14 launches spanning September 1. Each lower station has equal weight in the combined squared error. No method is allowed to select its own verification dates.

Compute signed errors by lead using only 2023. Add the 10th and 90th percentiles to each forecast for the nominal 80% interval. The interval score is width plus ten times the distance outside it. The Brier score tests the empirical probability above 17.5°C. On complete days repeat yesterday's centred hourly profile about the new mean, using a flat profile when necessary. Count actual hot days, missed days and false warnings separately, and also count distinct observed dates. The ±0.3°C stresses are scenarios. The station screens are indicators of heat exposure and do not by themselves establish harm to fish.
