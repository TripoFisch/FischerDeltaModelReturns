# Can other thermometers anticipate the next hour of warming?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/delta-heat-turner-thermal-peers-20261230.html) · Bay-Delta water pathways · 2026-12-30 · completed

Comparing nearby gauges with their own recent temperatures improved the one-hour estimate at all five transfer stations. It required no modeled currents.

## Question

Does a difference between recent local and regional temperature anomalies help away from the original pair, including sites with no inflow proxy?

## Method

Subtract the trailing 25-hour average at each thermometer. Relax the target toward the median departure at other gauges over half a lunar tide. Require three peers. Compare with local change, the prior day, regional change and adaptive responses.

Score after 49 hours of context at each start. Use no future measurements in the predictors and hold when information is missing. Evaluate Turner and Rough and Ready Island separately from five transfer targets.

## Measured

The transfer group included Mallard Island, Rio Vista, Beldon Landing, Holland Cut and Old River at Highway 4. Old River had five supported periods and the others had seven. There were 9,195 matched hourly comparisons across these five.

## Results

The fixed shared response reduced mean error from 0.10973 to 0.10602°C, a 3.38 percent reduction. It beat holding on all seven starts and at all five transfer sites. The fitted peer response scored 0.10791°C. The local-only response failed the stability checks.

At Turner and Rough and Ready Island the fixed estimate also improved all seven starts, averaging 0.11950°C against 0.12444°C holding.

## Physics

The earlier ungated contrast helped without a directional inflow. Nearby thermometers may register a common thermal forcing at different speeds.

## Prediction

The one-hour transfer test passed the declared research checks. It does not demonstrate an operational gain.

## Decision

Keep this as a research candidate. Test longer lead times, delayed data and exclusion of the original two stations.

## Limitations

These are transfer sites on earlier development dates. The thermometer archive does not establish whether observations would have arrived before launch. Nearby records share weather and tidal cycles.

## Reproduction

Run review_velocity.py in the evidence folder to check scores and controls without private measurements. README.md describes how to rerun the measurements with the original private archives.

## Record history

- 2026-12-30 · Registered the question and comparison rules before examining the new evidence.
- 2026-12-30 · The one-hour regional departure method passed the transfer test without changing production.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/delta-heat-turner-thermal-peers-20261230.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/delta-heat-turner-thermal-peers-20261230.json)
