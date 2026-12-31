# How much of the late Freeport miss predates the constant input?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/freeport-tail-20261231.html) · Forecast scoring · 2026-12-31 · completed

Just over half of Freeport's second-week squared flow error occurred before the incoming rate became constant. An intervention first applied at that cutoff could not correct the earlier excess water.

## Question

Would fixing only the held tail have removed the large second-week discrepancy?

## Method

Split each second week at the first permanently constant instantaneous source setting on the November 19 launch. Reuse this lead time in the five earlier replays. Repeat at the transport clock, one hour either side and with the last four hours of each segment removed.

Compare original Sturgeon and DSM2 flows on identical samples. Include the three previously verified supply alternatives as sensitivities. Keep the two sloughs' combined flow on the original four-gauge support.

Calculate an optimistic lower limit for the whole week's RMS error by replacing all errors from the cutoff onward with zero. Retain all earlier error and the full observation count.

## Measured

Matched flow, RMS and signed bias before and after each cutoff, share of squared error before the cutoff and the optimistic floor for perfect correction afterward.

## Results

Before the +252.5-hour cutoff, 337 measured Freeport flows averaged 300.81 m³/s against Sturgeon's 587.40. Afterward, 316 readings averaged 289.75 against 591.72. RMS errors were 303.37 and 305.81. Both solvers had 304.55 m³/s RMS error for the week.

The earlier part contributed 51.2% of the original week's squared error at Freeport. This share was 51.4% on the transport clock. Across timing and trimming sensitivities it ranged from 50.6% to 51.9%. Even a perfect correction of the entire constant segment would leave 217.94 m³/s RMS error under the nominal split.

Sutter had 53.9% of its error before the cutoff, Steamboat 51.0% and the Sacramento above the Delta Cross Channel 52.6%. On 637 common four-gauge samples the sum of the sloughs missed by 121.54 m³/s RMS. The earlier share was 54.7%, leaving at least 89.86 even with a perfect correction to the final segment.

The original upstream input continued to vary in the corresponding late periods of all five earlier starts. Freeport mean bias before the split stayed below 8 m³/s in magnitude in each of them.

The previous 25-hour mean supply experiment reduced November Freeport errors on both sides, to 74.33 and 75.25 m³/s. Its first-week and other-site failures remain unchanged.

## Physics

The water supply already exceeded Freeport observations during the varying part of week two. A constant tail prolongs that excess. It cannot explain discrepancies that occur earlier.

## Prediction

This breakdown bounds a late-only correction. It does not establish when guidance actually ran out, whether an upstream weather forecast failed or how rapidly a real correction would propagate.

## Decision

Do not replace the final supply alone and claim the problem solved. Validate the arriving water and its issue history through the rise as well as the final hold.

## Limitations

The cutoff uses hindsight and is for diagnosis only. There is one late constant case. A hypothetical correction with zero error is not a deployable forecast.

Some stations lack a complete week. On the November 2 start no Steamboat week-one flow was available. The check retains that absence and counts no fabricated samples.

## Reproduction

Run free_tail.py then verify_tail.py with the preserved historical inputs as in reproduction.md.

## Record history

- 2026-12-31 · Registered the protocol before opening new results.
- 2026-12-31 · Do not replace the final supply alone and claim the problem solved. Validate the arriving water and its issue history through the rise as well as the final hold.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/freeport-tail-20261231.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/freeport-tail-20261231.json)
