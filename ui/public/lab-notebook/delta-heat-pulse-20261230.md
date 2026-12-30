# How long does a Sacramento River heat pulse take to reach Rio Vista?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/delta-heat-pulse-20261230.html) · Bay-Delta water pathways · 2026-12-30 · completed

A day of water entering one degree warmer produced a clear signal at Rio Vista in all seven simulations. The first meaningful change came 38 to 103 hours later. The largest response arrived three to six days after release.

## Question

Does a one-day change in incoming temperature propagate with the water, and where can it alter the Delta forecast?

## Method

Warm and cool only the named Sacramento River input by one degree during the first 24 hours after issue. Reuse the same flows, atmospheric forcing, prior water temperatures and other heat sources in both trials. Compare half their difference to an unheated water marker entering over exactly the same five-minute intervals.

Measure the first quarter-hour above 0.01 per unit released, the first peak and the time by which half of the total positive signal reached each channel. Check that averaging the two thermal trials recovers the unchanged simulation within 0.05°C. Require a detectable response at Rio Vista on five of seven starts.

## Measured

Check the 2026 starts of August 19, September 3 and 18, October 3 and 18 and November 2 and 19 at six channels through 332 or 334 hours. Verify unchanged earlier values and relative conservation residuals below one part in ten million.

## Results

The Rio Vista peak ranged from 0.144 to 0.323°C and arrived after 73.5 to 143 hours. The first detectable change arrived within half an hour of the water marker on every start. Peak heat sensitivity was 66 to 86 percent of the marker peak. Half the total thermal response arrived 2.25 to 6.75 hours earlier than half the water signal.

October 18 and November 2 had the longest delays. The first meaningful response took more than four days in both cases. On the other starts it took 38 to 53.25 hours.

Only 23 of the 35 other channel and start combinations exceeded the detection threshold. No other station reached 0.044°C per degree released. The midpoint departure never exceeded 0.0011°C. Heat and marker conservation checks passed.

## Physics

The model moves the heat and the incoming water together. The tail of the thermal signal is weaker than the water marker alone predicts. Continued heat exchange along the route can account for this pattern.

## Prediction

This sensitivity experiment tests timing inside the model. A forecast still needs an estimate of the incoming temperature.

## Decision

Use the measured response to check proposed upstream forecasts against full transport reruns. Keep the current solver unchanged.

## Limitations

The marker follows the simulated flow field. We have no independent tracer measurements to establish the true travel time. The estimate applies to a pulse beginning at issue. Later releases could encounter different tides, discharges and weather.

## Reproduction

Run review_scores.py in the evidence folder to check scores and controls without private measurements. README.md describes how to rerun the measurements with the original private archives.

## Record history

- 2026-12-30 · Registered one-day warm, cold and passive markers, conservation and timing criteria before simulation.
- 2026-12-30 · All 21 runs passed the numerical checks. Rio Vista had a detectable model response on seven starts.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/delta-heat-pulse-20261230.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/delta-heat-pulse-20261230.json)
