# How much of the Vernalis error belongs to a single reading?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/vernalis-trace-20261231.html) · Forecast scoring · 2026-12-31 · completed

A single December 16 reading supplied 98.87% of day-one squared error for the two-arm route and 99.25% for holding. The first quarter-hour screen missed it. Its removal as a diagnostic did not reverse the loss to holding.

## Question

Could isolated flow excursions or repeating the same target across launches explain much of the squared error at Vernalis?

## Method

We reproduced all raw errors at Vernalis using the earlier independent trajectories. For each treatment we grouped squared errors by the actual time measured, including observations shared by many starts. We omitted the largest contributor for holding only as a common sensitivity check.

Separately we searched for an immediate rise and fall, or fall and rise, at exact 15-minute neighbors. Both changes had to exceed twelve times the preceding typical change and return to within ten percent of each other. We required 48 earlier adjacent pairs. Three synthetic tests covered a spike, sustained change, gaps and target reuse.

## Measured

Contributions to squared discharge error, distinct measurement times, median and 95th percentile absolute errors and paired sensitivity in m³/s. The trace screen uses unmodified observations and reports timing support.

## Results

The largest single epoch was December 16 at 15:45 UTC. In the 14-day cohort that target contributed 12 times. It accounted for 72.50% of the two-arm method’s squared error and 96.33% of holding’s. The first-day median absolute error was 0.512 versus 0.283 m³/s for holding.

The raw first-day root mean squared errors were 11.451 against 11.426 m³/s. Omitting that one common observation gave 1.215 against 0.989. Removing all 12 uses in the 14-day cohort gave 9.558 against 2.972 instead of 18.218 against 15.503. Neither diagnostic supports adoption.

The exact-neighbor test flagged a different reversal on December 9 at 03:00 UTC. It found 2,671 ordinary readings and 58 others lacked a required neighboring point. Four long-window pairings contained that separate December 9 time.

## Physics

Flow at one station can be inferred from measured water level. A matching movement in both recorded quantities may have one cause. A real wave or local disturbance cannot be ruled out by a screening threshold.

## Prediction

This is a retrospective leverage diagnostic. The measured target remains in every primary result.

## Decision

Keep every raw score and the transfer rejection. Inspect the true time intervals between reported measurements around the dominant residual.

## Limitations

The previous and next quarter hours are both required by this screen. Irregular observations can defeat it. It must never control a forecast or serve as an instrument tolerance.

## Reproduction

Use the original Vernalis imports with this directory on the Python path. Run test_trace.py. Run trace_review.py with the private trajectory directory, vernalis_transfer_20261231/summary.csv, the observation database and a new destination.

## Record history

- 2026-12-31 · Registered the protocol before opening new results.
- 2026-12-31 · Keep every raw score and the transfer rejection. Inspect the true time intervals between reported measurements around the dominant residual.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/vernalis-trace-20261231.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/vernalis-trace-20261231.json)
