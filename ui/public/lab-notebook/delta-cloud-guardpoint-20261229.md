# Does a time-limited local correction survive the three full reference tests?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/delta-cloud-guardpoint-20261229.html) · Bay-Delta water pathways · 2026-12-29 · completed

A tidal-day time limit nearly removed the largest local failures but did not clear all checks.

## Question

Advective displacement and loss of representativeness could act together.

## Method

Combine departure and earlier replay trust. Compare permanent memory against one local tidal day and a weekly decay. Separately cap the change to the 3% challenge magnitude at each model time and to the observed tidal range. Retain the uncapped result for scale. Fail closed at sites without sufficient prehistory.

## Measured

Freeze all formulae and eligibility rules before computing paired results. Require at least 126 of 168 preceding hourly slots and a recent reading, then at least 24 paired target readings. Show week two, day 14 and seven original veto periods. For candidate transfer require improved mean and median, no loss in held-reading or standard DSM2 wins and no station-period more than 5% worse. Evaluate the eight omitted gauges separately and only use their own earlier history in a clearly identified point-product comparator.

## Results

The combined rule improved the mean to 414.16 µS/cm with 134 losses above five percent across the seven protected bands. Weekly fading gave 422.13 and 74. A tidal day gave 431.00 and six.

Even limiting each adjustment to 3% of the forecast at that time left 117 over-limit errors for the combined rule. A bound on concentration is not a bound on error.

## Physics

The lifetime of an observation depends on how fast new water replaces it.

## Prediction

None of these methods met every non-regression check.

## Decision

Use transport time as a separate test. Retain the baseline.

## Limitations

Repeated development replays with historical forcing. DSM2 QUAL covers only three shared dates. Five better aligned locations and a wider set of seven are shown separately. The two additional marsh gauges carry no direct DSM2 result here. Public forecast skill remains untested.

This predicts what the sensor may read. The water, temperature, salt mass and station-independent maps are untouched. The conditional model uses later field boundary values. The cadence and availability of earlier observations are reconstructed. Seeing the same six cases repeatedly is development, not blind validation.

## Reproduction

Use the study guide and pinned inputs. Preserve the case clocks, station exclusions and earlier controls. Recreate intermediate arrays in separate private scratch.

## Record history

- 2026-12-29 · Registered the method and acceptance tests before looking at its results.
- 2026-12-29 · Recorded the results and the decision. No deployed settings changed.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/delta-cloud-guardpoint-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/delta-cloud-guardpoint-20261229.json)
