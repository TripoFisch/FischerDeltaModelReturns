# Can the clock certificate survive a JSON round trip?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/marineheat-typed-20261229.html) · Water temperature on a marine edge · 2026-12-29 · completed

An input check stopped before the summer scores because JSON preserves coordinates as lists.

## Question

Does the July control use the same USGS locations and sample offsets as its archived clock?

## Method

The first wrapper stopped before computing a single July prediction. All four 'locations' fields are sequences of coordinate tuples in memory and lists after JSON publication. Direct Python equality fails. The original paired offsets peaked at 0 and 53 seconds. Preserve the stopped suffix warm.sha256, response.py and summer_air.py unchanged. Record the assertion and exact type differences in a replay check.

Create typed.py, replace only the water lookup by a reader that requires strict JSON equivalence across the entire clock after serialization, and check the same ±90 second bound. Compare every arrival with its equivalent JSON reading. If additional barriers arise, log them before further action. All forecasts continue to use frozen response.py and reservoir.py.

## Measured

Require identical serialized clock objects in all four records. Reapply the original score rules without adding a single target or skipping any original check. Seal July NOAA results until the earlier studies finish.

## Results

All four archive clocks differed in representation only in the locations field. Serializing the new report to the same JSON form removed every difference.

All reports passed the original 90-second bound. The largest observed offsets were 0 seconds in 2016 and 53 seconds in 2017. The initial failure is reproducible.

## Physics

No coordinate, accepted reading or clock was adjusted.

## Prediction

The summer score uses the frozen forecast equations. This check certifies data identity only.

## Decision

Use the JSON comparison for this replay. Preserve the original failing reader and the exact clock records.

## Limitations

Serialization tests certify the identity of past clock evidence. They cannot establish field calibration or observation accuracy.

A station hindcast cannot authorize an operational change. No deployment.

## Reproduction

Run quickcheck.py for the compact numerical audit, then use the linked replay guide for the complete computation. The input index distinguishes historical publications, station files and code identities.

## Record history

- 2026-12-29 · Registered hypotheses, calendar and acceptance rules before the calculation.
- 2026-12-29 · Use the JSON comparison for this replay. Preserve the original failing reader and the exact clock records.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/marineheat-typed-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/marineheat-typed-20261229.json)
