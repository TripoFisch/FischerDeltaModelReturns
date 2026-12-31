# Was water already missing between Rumsey and Yolo before the flood?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/cache-lateral-20261231.html) · River routing · 2026-12-31 · completed

Subtracting simultaneous gauge readings greatly overstated water entering Cache Creek in one major storm. Accounting for water already moving between stations and then estimating tributary inflow cut error from 70.48 to 29.94 m³/s across 20 earlier storms.

## Question

Does matching the downstream gauge against routed water separate earlier stored water from real side inflows better than subtracting simultaneous station medians?

## Method

We separated transport through the reach from the water added or removed at its outlet. We compared the previous day at Yolo with what the routing calculation actually sent there. Five predeclared source estimates included the median difference, the volume difference, a bounded flow ratio and two ways to approximate flow from the additional 18.2 percent drainage area. Each was tried after two stores and after the slow-margin channel.

Three tests reproduced the previous host calculations, checked the prior water account and tested zero flow and exclusion of future data. The later five years remained closed. The previous four storms and the new 20-event development period received identical treatment.

## Measured

Paired discharge RMSE and MAE in m³/s, rise and crest errors in hours, signed and absolute integrated volume errors, inferred source and negative-flow corrections in m³, support and leave-one-storm-out gains.

## Results

In the 20-event hourly set the median difference reduced root mean squared error from 70.48 to 42.49 m³/s with two stores. The mean gave 42.38. The bounded ratio scored 42.91 but lost four or more common timing pairs. Tributary flow with the same travel gave 31.99. Shorter travel distributed across the reach gave 29.94, winning 15 of 20 comparisons against two stores. This gain survived each single-storm omission. The 15-event quarter-hour set gave 34.02 against 52.12.

On 10 January 2017, comparing simultaneous medians added 69.7 million m³ to the 72-hour window. Matching routed water reduced this to 6.6 million. With the distributed source, the estimate was 5.8 million. Signed volume error fell from 61.9 to −2.1 million m³. This is an inferred correction, not a tributary measurement.

The distributed estimate also reduced the four previously studied storms from 11.67 to 9.27 m³/s. It improved just two of four storms against two stores. First-rise error worsened from 8.50 to 8.75 hours. On 3 January 2026 the first rise still came at hour 68 against the measured 38. The same-travel estimate reduced the common-threshold error from 8.75 to 1.50 hours across these events but left the first-rise error unchanged.

The slow-margin host with distributed inflow scored 38.71 m³/s against 73.21 without it. It still missed the peak-time requirement. The registered water accounts closed within 0.00001 m³. The aligned and distributed corrections needed no outlet clipping on the earlier hourly sample.

## Physics

A downstream reading can still include water released earlier upstream. Pairing the stations at identical times can treat this stored water as a real lateral source and add it a second time. Drainage area supplies a first estimate for nearby runoff. Its timing depends on which tributaries received rain.

## Prediction

These are large gains in a development sample containing major floods. The four newer storms show why a large flow gain does not guarantee correct onset. Verification on different years is required.

## Decision

Keep the matched prior-day water account and the shorter tributary travel estimate for separate verification. Do not introduce either into production.

## Limitations

The outlet term is an inferred source or sink. It cannot identify local runoff, a diversion, seepage, previous storage or an instrument bias by itself. Equal runoff per unit area can fail in patchy storms. Observed upstream flow was available throughout.

## Reproduction

Run the lateral-water commands in cache_flood_20261231/README.md and check the two USGS metadata receipts in areas.json.

## Record history

- 2026-12-31 · Registered the protocol before opening new results.
- 2026-12-31 · Keep the matched prior-day water account and the shorter tributary travel estimate for separate verification. Do not introduce either into production.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/cache-lateral-20261231.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/cache-lateral-20261231.json)
