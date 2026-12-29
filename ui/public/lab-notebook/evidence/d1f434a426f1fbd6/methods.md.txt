# Methods and data guide

## Time and location

For each preselected issue, [the archived inputs](sources.json) retain source identifiers, modification and retrieval clocks, hashes and request URLs. [NOAA's point definitions](https://www.cnrfc.noaa.gov/documentation/UpperSacramento_definitions.pdf) distinguish regulated main-stem flows at BDBC1, BTCC1, CLUC1 and WLKC1 from Moulton, Colusa and Tisdale overflow at CLSC1, CLAC1 and TISC1. Use [the prior matching table](../bay_tributary_route_20261229/methods.md) for California observations. The posted [Butte City point](https://www.cnrfc.noaa.gov/graphicalRVF.php?id=BTCC1) is rounded to two decimal places.

The [station projections](stations.json) place Butte City, Moulton, Colusa Weir, Colusa, Tisdale and Wilkins in that order along Sturgeon's river axis. Moulton is 608 m and Colusa Weir 484 m off the axis. These offsets include bank and overflow geometry. Treat their closest positions as approximate junctions. The [state's descriptions](https://water.ca.gov/News/Blog/2024/Feb-24/Weirs-on-the-Sacramento-River-100-Years-of-Flood-Control) identify Moulton and Colusa spill toward Butte Basin and Tisdale spill toward the Sutter Bypass.

Retain hourly CDEC flow sensor 20 in cubic feet per second converted to m³/s. The [previous clock design](../bay_river_pulse_20261229/design.md) uses an eight-hour shift from standard time to UTC, additional one-hour sensitivities, a 10 UTC startup cutoff and 08 UTC scoring on the following day. Forecast source modification after the nominal issue and before that scoring time is a proxy for availability. The ensemble count was 43, 44 and 42 in the three groups. Column identity is retained through time at one point. Corresponding columns at different points need not identify the same weather history.

## Methods in the tables

- **Direct** uses the issued downstream prediction or mean. **Hold** carries the last known reading. **Prior** sends the mean forecast through a 12-store travel law in each reach and then applies the historical winter gain and loss relationships.
- **Member** routes each individual Bend trace through both reaches before averaging. Wet and dry possibilities can therefore encounter different bypass losses. **Front** and **wide** change the lower reach to the measured-section and wide-channel storage laws respectively. **Parallel** changes the upper reach to the slower overflow path. **Distributed** applies earlier daily lag weights to hourly pulses at 24-hour spacing.
- **Explicit** starts from Butte City guidance. Move downstream to each weir, deduct available forecast export, then continue. The same pointwise mean approach without spills is **no_exports**. Transit is about 6.6 hours into Colusa and another 11.9 hours to Wilkins. One-kilometer changes in the Butte City origin give **advance** and **retard**. **Fast** and **slow** use 1.25 and 0.8 times the earlier historical speeds. **Spread** sends a quarter of each pulse at half and another quarter at one and a half times the normal delay, leaving half at its original travel time.

Explicit withdrawal amounts were never greater than the available flow in the main explicit test. The first forecast rate initializes the travel segments. Starting them dry could influence one scored hour for the simple translated route. No measured future weir observation drives the computation. Individual nominal weir forecasts and the adjusted main-stem point forecasts need not form a single closed volume budget. A good match may use related measurements and agency corrections.

## Interpretation

Read the [frozen protocol](design.md) for lead support, event matching and decisions. The high-flow threshold comes from the earlier daily training sample. A warning here is a research threshold crossing. It does not indicate an agency flood watch. Counting every issue-hour weights a single storm multiple times. A peak separated by at least 49 hours must have 24 fully measured hours on both sides. The qualifying observations in overlapping issues are not independent events.

Scores with prefix `scores` give each point rule and forecast. Fields under `point` retain the [prior score format](../bay_river_pulse_20261229/methods.md). Event arrays list Colusa then Wilkins. Each matched episode gives start and peak hour differences, discharge difference and an edge flag. Each crest record gives observed and predicted hours, observed and predicted discharges, signed hour error, high detection and window edge. Stress and leave-out values are positive for improvements over the named reference.

The full ensemble score vectors list CRPS, Brier score, coverage, width, fraction of missed hours, fraction of false hours, average reported probability and observed event fraction. CRPS equals the average absolute discharge error of the traces minus half their average pairwise absolute difference. The Brier score averages squared probability errors. For both, lower is better. The intervals span the 10th and 90th percentiles. Probability warnings require at least half the traces to be high. Timing summaries instead use the forecast mean.

