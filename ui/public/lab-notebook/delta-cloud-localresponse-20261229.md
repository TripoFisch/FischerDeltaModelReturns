# Can observed tidal excursion determine when to trust the last salt reading more than the model?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/delta-cloud-localresponse-20261229.html) · Bay-Delta water pathways · 2026-12-29 · completed

Relative tidal and day-to-day variability is informative at individual instruments, with large exceptions.

## Question

The initial value may be effective in a homogeneous reservoir. A rapidly changing site needs a mobile predictor.

## Method

Build a strictly prior mixture from the ratio of tidal energy to between-day variability in the preceding week, and compare its complement. Contrast against fixed equal weight, a tidal time-scale decay and a seven-day decay. Include a median of three forecasts and a bounded local-amplitude innovation. No tuning across sites. Report the measured gains and the largest costs in absolute units.

## Measured

Freeze all formulae and eligibility rules before computing paired results. Require at least 126 of 168 preceding hourly slots and a recent reading, then at least 24 paired target readings. Show week two, day 14 and seven original veto periods. For candidate transfer require improved mean and median, no loss in held-reading or standard DSM2 wins and no station-period more than 5% worse. Evaluate the eight omitted gauges separately and only use their own earlier history in a clearly identified point-product comparator.

## Results

Weighting the model by earlier tidal variance relative to the sum of tidal and daily variation cut full-period mean RMS error from 433.93 to 407.07 µS/cm. Of 233 starts, 167 improved. It beat holding 142 times in 231, compared with 96. The complement averaged 532.74, fixed half weight 415.83 and a median of the three forecasts 500.26.

At the eight hydraulically omitted gauges mean error declined from 818.71 to 748.63, with 31 of 48 beating holding. The point method had each instrument’s own earlier values. These gauges remain omitted only from the physical model.

Week two improved from the standard replay to 439.80 and day 14 from 434.73 to 428.13. The method still failed 357 station windows, increasing one full-period error by 1,242.81 at National Steel.

## Physics

Tidal energy helps distinguish a mobile station from one near equilibrium, but yesterday’s variability can miss a new supply of salt or freshwater.

## Prediction

This is a conditional point forecast that changes no channel state. It is unsafe as a universal replacement.

## Decision

Reject the unconditional mixture. Check whether an earlier flow change or already predicted front can veto it before launch.

## Limitations

Repeated development replays with historical forcing. DSM2 QUAL covers only three shared dates. Five better aligned locations and a wider set of seven are shown separately. The two additional marsh gauges carry no direct DSM2 result here. Public forecast skill remains untested.

This predicts what the sensor may read. The water, temperature, salt mass and station-independent maps are untouched. The conditional model uses later field boundary values. The cadence and availability of earlier observations are reconstructed. Seeing the same six cases repeatedly is development, not blind validation.

## Reproduction

Use the study guide and pinned inputs. Preserve the case clocks, station exclusions and earlier controls. Recreate intermediate arrays in separate private scratch.

## Record history

- 2026-12-29 · Registered the method and acceptance tests before looking at its results.
- 2026-12-29 · Recorded the results and the decision. No deployed settings changed.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/delta-cloud-localresponse-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/delta-cloud-localresponse-20261229.json)
