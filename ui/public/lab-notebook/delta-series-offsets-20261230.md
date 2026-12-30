# What happens to a flood pulse when a parcel starts halfway through a minute?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/delta-series-offsets-20261230.html) · Bay-Delta water pathways · 2026-12-30 · completed

A correct minute average still moved some releases the wrong distance when their start time fell between records.

## Question

What happens to a flood pulse when a parcel starts halfway through a minute?

## Method

Compare the stored series with interval-aware steps and an integrated water curve on the same time grid.

## Measured

Measure displacement against the known integrated current, saved interval totals and mass balance.

## Results

With minute data, ordinary sampling missed 344 of 576 positions by over ten centimetres. Holding each mean in the earlier midpoint probe missed 280. Limited slopes missed 272.

Splitting the move at the change and using cumulative water passed each missed zero, forward and backward. Every path retained its unit mass.

With quarter-hour records each of the two methods reproduced the represented mean but missed 284 of 576 true positions. The largest discrepancy from the minute solution was 153.36 metres.

## Physics

Water travels throughout an interval. A release or a reversal may occur inside a single tracer step.

## Prediction

No improvement in forecast skill is inferred.

## Decision

Keep the two integration approaches for further tests. Check whether a correct volume also gives the right branch at a fork.

## Limitations

The release lasts one instant. All motion is in a constant-area channel and the prototype knows each move length.

These synthetic tests do not measure forecast accuracy or live map rendering.

## Reproduction

Follow the guide to rerun both versions or verify the saved cases.

## Record history

- 2026-12-30 · Registered before testing the read paths.
- 2026-12-30 · Keep the two integration approaches for further tests. Check whether a correct volume also gives the right branch at a fork.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/delta-series-offsets-20261230.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/delta-series-offsets-20261230.json)
