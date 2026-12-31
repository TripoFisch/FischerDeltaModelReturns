# Does collecting a reading twice erase what we knew at forecast time?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/river-receipt-identity-20261231.html) · Forecast verification · 2026-12-31 · completed

The next buoy download made 31,836 previously available, unchanged readings look late in a retrospective query. Recording refresh time separately retained this evidence with fewer database changes.

## Question

How often does the next collection make an earlier reading look unavailable, and can we avoid that for buoys without concealing corrections?

## Method

Compare the retained 02:52 UTC and 07:15 UTC numerical records on 31 December 2026. Use the common ten days ending at the 04:45 UTC forecast origin for buoy, state, federal river and tide observations. Require an unchanged station identity and unit, valid observation time and value and an actual first-snapshot receipt before the origin. For every repeat classify a value or qualifier revision separately from an unchanged copy. Never treat a correction as the older value. Report absent later observations separately and do not infer what happened between collections.

Replay a buoy-only update in a disposable database. For each series keep its last attempted refresh of the latest timestamp separately from the receipt for the present value. Test NULL, partial updates, out-of-order samples, changed quality flags, changes back to earlier values and empty batches. Require the same values, qualifiers, row counts and last-contact behavior as the ordinary store. Require all changed values to take their actual new receipt. Compare changed SQLite rows and elapsed time over five repetitions of each policy in alternating order. Keep all issued forecasts and archives intact.

Count loss of eligible readings and complete series, separately at each source and for the known six-hour lag at the Grizzly Bay salt gauge. Never substitute or manufacture old receipts. A snapshot pair does not establish forecast skill. A change of salt initialization requires its own later verification.

## Measured

Gauge samples and series with lost evidence of availability at the cutoff.

Rows modified and elapsed time for repeats in an isolated local store on the compute server.

## Results

The later buoy snapshot hid 31,836 of 31,871 unchanged readings at the prior cutoff. In 22 of 33 series none of the earlier readings were still eligible. The same issue affected 27,608 state readings, 1,069 tide-station readings and 141 federal river readings. Two state readings changed value or quality and were correctly treated as separate versions.

All 100 conductivity readings at the six-hour Grizzly Bay lag remained available. This particular pair of snapshots gives no evidence of an effect on that salt initialization.

Each of five repetitions per method wrote 32,251 rows in the conventional trial and 448 including endpoint contacts in the conditional trial. Median elapsed time in memory fell from 33.92 to 31.34 milliseconds. Values, versions and latest contacts matched their expected results.

## Physics

A station observation and the moment of collection are different facts. A repeat download cannot tell us that the water changed or that a gauge was offline.

## Prediction

The early and late copies show why a later database can understate input availability. No forecast errors were reevaluated.

## Decision

Test separate refresh tracking first on untagged buoy data. Keep historical archives and salt inputs unchanged until a release candidate has been verified against the actual store and forecast initialization.

## Limitations

The two snapshots can miss intermediate revisions. These are retrospective source diagnostics. A newer fetch timestamp is proof of later contact, not proof of late first arrival.

## Reproduction

Use the two original database fingerprints and the commands in README.md. The synthetic cases include missing values, changed quality, older partial updates and revisions that return to the initial value.

## Record history

- 2026-12-31 · Recorded the comparison, prior inputs and decision criteria before evaluating outcomes.
- 2026-12-31 · Test separate refresh tracking first on untagged buoy data. Keep historical archives and salt inputs unchanged until a release candidate has been verified against the actual store and forecast initialization.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/river-receipt-identity-20261231.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/river-receipt-identity-20261231.json)
