# What if we first test the ranges on a whole missing fortnight?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/delta-heat-recalibration-20261230.html) · Bay-Delta water pathways · 2026-12-30 · completed

Rehearsing the uncertainty estimate on missing earlier events reached 79.3% coverage against an 80% target. The score improved against the uncalibrated adaptive band on only one of four starts.

## Question

Do bands learned from one period and checked on another give better protection than an error distribution fitted once?

## Method

Hold out each earlier issue in turn, predict its errors from the remaining earlier issues, then use those misses to recalibrate the original margins.

## Measured

Measure out-of-start coverage, range width and interval score, including the worst lead and gauge and unequal reporting frequency.

## Results

The adaptive correction lifted coverage from 76.6% to 79.3%, with width increasing from 1.568 to 1.661 °C. The penalty for width and misses decreased from 2.329 to 2.310 °C.

Coverage on October 3 rose from 51.2% to 57.0%. November 2 reached 97.6%. Coverage on the partial final day was 73.5%, despite a width of 2.50 °C.

The other three corrections covered 75.9–77.4% and had at most one start with a lower penalty than their corresponding uncorrected band.

## Physics

Withholding an entire event together avoids using simultaneous neighboring thermometer readings to predict that missing event.

## Prediction

A regional average close to 80% hides a large difference between the most and least reliable dates. Extra width was costly on three starts.

## Decision

Withhold recalibrated ranges. Keep the event-level test to check whether a future improvement extends across different weather.

## Limitations

Four related development starts from October and November 2026 use reconstructed hydraulics. All earlier training readings have late or unconfirmed retrieval times. These historical calculations cannot establish operational reliability.

Each inner fit has only two to five earlier issues. It can use other earlier dates on both sides of its omitted event. All finish before the actual target.

## Reproduction

Use the comparison guide from the project root. The checks work with the committed reports. Reproduction from measurements requires the verified private archives.

## Record history

- 2026-12-30 · Registered before evaluation.
- 2026-12-30 · Withhold recalibrated ranges. Keep the event-level test to check whether a future improvement extends across different weather.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/delta-heat-recalibration-20261230.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/delta-heat-recalibration-20261230.json)
