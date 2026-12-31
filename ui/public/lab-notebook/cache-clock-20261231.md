# Which flood pulse drove the large rise error at Yolo?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/cache-clock-20261231.html) · River routing · 2026-12-31 · completed

One storm caused 31 of the 34 hours of total first-rise error with two stores. On 3 January 2026, a first pulse at Yolo crossed half-height. The model only crossed during the second pulse.

## Question

Did routing put the crest in the wrong place, or did an earlier pulse change which hour crossed half-height?

## Method

We reproduced the four dates, all hydrograph errors and earlier clocks before checking the number of half-height crossings. We retained missing edge peaks. We measured the first crossing of the observed threshold and the last rise to each curve’s half-height before its maximum.

## Measured

Signed errors in hours, all upward half-height crossings within each window, edge availability and contribution to aggregate first-rise error.

## Results

In the event starting 3 January, Yolo crossed half-height at hours 38 and 67. With two stores the first and only crossing came at hour 69. The peak was too close to the edge to score. The early pulse still matters even though the later rise was only two hours late.

Across four storms the two-store first-rise absolute error was 8.50 hours against 1.75 hours for a fixed shift. On the rise nearest the maximum both had 1.25 hours of error. At the common observed threshold both missed the early January pulse by over 30 hours. Average error at that threshold was 8.75 hours with two stores and 9.25 with a fixed shift.

## Physics

Smoothing reduced one early pulse below the threshold. The large timing difference therefore combines a height error with two separate flood pulses. The fixed shift also missed the measured threshold in that event.

## Prediction

The earlier timing regression is genuine for the first crossing. It does not establish that travel of the later pulse was 31 hours too slow.

## Decision

Keep all four clocks. Investigate water gain or loss between stations alongside wave speed. Preserve the current operational model.

## Limitations

These four storms were already examined. The end of the January window censors the crest. The comparison diagnoses the threshold failure and does not isolate an intervening source of water.

## Reproduction

Run the private reproduction in cache_archive_20261231/README.md. The earlier aggregate digest is checked against the full local recalculation.

## Record history

- 2026-12-31 · Registered the protocol before opening new results.
- 2026-12-31 · Keep all four clocks. Investigate water gain or loss between stations alongside wave speed. Preserve the current operational model.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/cache-clock-20261231.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/cache-clock-20261231.json)
