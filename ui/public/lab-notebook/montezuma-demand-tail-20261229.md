# Why did the September salt estimate slip on the last day?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/montezuma-demand-tail-20261229.html) · Suisun Marsh · 2026-12-29 · completed

The September 3 run suffered a sustained low bias on its last day at Tom Paine. An isolated bad reading cannot explain the loss under fractional withdrawals.

## Question

Did the loss come from a few readings, location support, average concentration or tidal swings?

## Method

Use the frozen station clocks and separate the error into mean and varying components. Check individual model terms and measurement sensitivities without changing any forecast.

## Measured

Daily matched conductivity, reading influence, whole hours, position and scale, both half days, level and withdrawals.

## Results

Over September 3's full 14 days the common fraction reduced conductivity error from 331.90 to 196.47 µS/cm, improving each of the first 13 days. On day 14 the original 222.27 became 246.10. Separate fractions, overlapping relays and a pressure-limited intake gave 246.36, 246.83 and 247.80. Holding the last reading gave 749.41.

The final day contained all 96 paired readings, six consecutive repeats and a largest adjacent jump of 74 µS/cm. Removing the single reading most influential for the comparison left a 10.14% loss. Using only whole hours left a 10.49% loss. Multiplying all readings by 0.97 or 1.03 did not remove the failure.

Mean measured conductivity was 1,812 µS/cm. The original trace averaged 1,628 and the common fraction 1,594. The error rose 7.72% in the first half and 15.73% in the second. Increases in squared mean bias accounted for 132% and 119% of the added squared error. Smaller centered errors partly offset that damage.

At the existing location, the junction term contributed about 84% of the 11,162 (µS/cm)² increase and the first cell about 16%. Moving the platform projection within 50 m did not remove the failure. Using only first-cell water shrank the loss below the 5% limit but left its sign unchanged.

At the platform the measured average water level was 4.07 ft, while the original and common fraction gave 2.10 and 2.11 ft. Nearby TPI and TPS had much smaller discrepancies. That warrants an investigation of datum, represented head and source water before ascribing this to the hardware.

## Physics

Algebra separates the junction and cell contributions at the existing interpolation weights. It cannot tell which physical process lowered the mean concentration or how representative one platform is of a cross-section.

## Prediction

The negative final day survived the observation challenges. Every candidate gave the wrong sign of improvement there despite the large advantage over holding steady.

## Decision

Keep the original score and forecast-day checks. Follow the source water and its residence time in the covered reach. Do not recalibrate a gauge, relocate it or add a calendar exception.

## Limitations

The September exception motivated this diagnostic. The imposed shifts are sensitivity tests and do not estimate instrument accuracy.

## Reproduction

Reproduce the Tom Paine demand and motion trials. Run tp_tail.py tp-demand dcommon dfraction followed by tp_tail.py tp-motion drelay dsuction. Each reviews the same August 19, September 3, October 3 and November 19 timestamps.

## Record history

- 2026-12-29 · Registered before inspecting the new numerical results.
- 2026-12-29 · Retained all readings and the September veto after temporal, spatial, robustness and algebraic checks.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/montezuma-demand-tail-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/montezuma-demand-tail-20261229.json)
