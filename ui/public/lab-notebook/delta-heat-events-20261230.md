# How accurately did we predict the strongest warming and cooling events?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/delta-heat-events-20261230.html) · Bay-Delta water pathways · 2026-12-30 · completed

The earlier projection got the direction right in 28 of 39 strongest daily changes. It predicted the strongest day within one day only 13 times. At Rio Vista on September 18 the projected event day was correct.

## Question

Does the earlier improvement also appear in 24-hour changes, the timing of the largest change and the daily cycle at Rio Vista?

## Method

Compare temperatures exactly 24 hours apart, requiring both quarters to have observations after issue. Find the largest absolute daily mean change for each station and start, using only full days with at least 80 valid pairs. Check predicted direction and magnitude that day and the distance to the strongest forecast day.

Subtract a centred daily mean for a separate timing diagnostic. Evaluate the same measured quarters against forecasts sampled up to six hours earlier or later. Test a single quarter-hour discrepancy separately on the original temperature scale. No shifted result changes the forecast score.

## Measured

Use six thermometers, seven open starts, 39 measured station histories and 46,089 valid pairs 24 hours apart. Average change errors over stations within each start, then dates equally. Positive event lag means the strongest modelled change occurred later.

## Results

The projected temperature estimate gave 0.2553°C root mean square error in 24-hour changes, against 0.2550°C for the corrected simulation, 0.2525°C for the original weather fallback and 0.2679°C for predicting no change. It won five dates against no change and four against the corrected simulation.

On the strongest measured days the projection had a mean absolute error of 0.330°C in the daily change, against 0.336°C for the corrected simulation and 0.405°C for holding. It gave the correct sign 28 times. The median absolute timing difference was two days, with 13 of 39 forecasts within one day.

On the September 18 Rio Vista start the largest measured daily change came on day four. The projection also picked day four. The corrected simulation picked day 13 and the original fallback day 11. The projection understated the observed cooling by 0.172°C on day four.

At that Rio Vista start the best integer-hour shift for faster variations was zero. Shifting by a single quarter hour in either direction changed the projection's full temperature error by less than 0.001°C on the common interior times.

## Physics

The September timing evidence does not support moving the station clock. Across the Delta a good mean temperature still leaves the timing of individual warming and cooling events uncertain.

## Prediction

The event comparison failed against the corrected simulation. Temperature level alone would hide the weakness.

## Decision

Preserve the original gauge and model clocks. Check the effect of a spread in arrival times and keep the event comparison alongside temperature level.

## Limitations

These are repeated historical starts. Peak dates can change when two events are close. Predicting the correct day does not guarantee the correct amount of cooling, nor does a small timing sensitivity establish that an instrument is accurate.

## Reproduction

Run check_public.py in the evidence folder to check scores and controls without private measurements. README.md describes how to rerun the measurements with the original private archives.

## Record history

- 2026-12-30 · Registered event selection and clock tests before calculating differences.
- 2026-12-30 · Scored 39 strongest events and the independent clock checks. The event comparison failed. No clock changed.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/delta-heat-events-20261230.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/delta-heat-events-20261230.json)
