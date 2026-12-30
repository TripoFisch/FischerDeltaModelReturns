# How often is there enough contemporaneous context to check a suspect river reading?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/budget216-admission-20261230.html) · Bay-Delta freshwater budgets · 2026-12-30 · completed

The surviving stamps support 5,409 distinct advances at 28 river gauges. Every one occurs in the single November 19 panel.

## Question

Which archived updates support a causal prior-value or neighborhood check, and how many are only retrospective copies?

## Method

Read only the earlier seven discharge windows, plus the signed November bypass overlap. Assemble a timeline in memory with observation and surviving write times kept separately.

Collapse equal effective receipts into a single update. Track previous usable measurements, gaps, history length and same-station revision limitations without assuming knowledge of earlier versions.

## Measured

Count available newest updates, first readings without context, support within two hours, quarter-hour availability, deeply late archive rows and independent observation clocks.

## Results

USGS supplied 4,211 advances and CDEC 1,198. Twenty-one USGS and seven CDEC stations had at least 100 advances with a recent prior reading.

The separate bypass archive was acquired after the tested interval. Under a synthetic 15-minute delay three of its four stations had enough support.

The surviving-clock replay counted 622 USGS and 802 CDEC aligned slots with a latest measurement more than two hours old.

## Physics

Of the 5,409 advances, 5,408 had both a preceding reading within two hours and at least twelve readings in the previous day. The one without context was the exceptional Vernalis point.

## Prediction

These counts support a warning study only. The other six historical windows have no contemporaneous changes recoverable from the surviving write times.

## Decision

Use the surviving clock separately from a fixed reporting delay. Test ordinary and empty-history behavior explicitly, and never infer a historical warning from a revised snapshot.

## Limitations

The storage snapshots retain one version per measurement. The surviving clock can yield a conservative latest-available history and cannot certify first receipt.

The minimum sample count is an eligibility check. It cannot distinguish repeated revisions from the exact observations used by the service.

## Reproduction

Follow the offline reproduction guide. Run the synthetic checks, rerun the analysis on the trusted archives and compare the resulting aggregate files exactly.

## Record history

- 2026-12-30 · Registered before evaluation at 18:35 UTC.
- 2026-12-30 · Closed at 18:37 UTC. Use the surviving clock separately from a fixed reporting delay. Test ordinary and empty-history behavior explicitly, and never infer a historical warning from a revised snapshot.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/budget216-admission-20261230.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/budget216-admission-20261230.json)
