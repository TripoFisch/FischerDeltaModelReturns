# How long can a local tide forecast remain coherent?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/river-mouth-horizons-20261229.html) · Bay-Delta water pathways · 2026-12-29 · completed

Letting a tide correction fade with forecast time kept 21 of 21 paired wins and removed the nominal shorter-window violations.

## Question

An error in frequency or local hydraulic lag accumulates. The observed oscillation can be informative initially without being trustworthy after a fortnight.

## Method

Use the continuous two-thirds field and the bounded trend requiring movement greater than the scale stress. Test fading the oscillation correction after a single day, one week, one fortnight, and with a Gaussian time envelope at a week. Include the unchanged impulse and original unrestricted variance rule. Score a different prior pressure control at the same fixed clocks. No target-specific constants.

## Measured

Use the existing six-case screen. Require finite nonnegative salt and relative transport residual under 1e-6. At least 24 matched readings per station and window. No loss above 5% in any of seven conductivity windows. Do not reduce wins over holding the last value overall or among excluded gauges. Average and median relative RMSE must not worsen overall or in week two. Check DSM2 QUAL on the three common dates at the seven nominal locations and five better matched ones, full duration and first five days. Do not recommend a physical change at the expense of any full-period win count. No hydraulic changes allowed in a salt-only trial. Follow favorable comparisons with an independent check and stress on starting data. No automatic live activation. The 17 recovered November sites and both mapped locations of two extra marsh sites are additional vetoes. Report any entry exceeding 5%.

## Results

The one-week and one-fortnight decays gave 425.29 and 423.23 µS/cm versus 433.93 regionally. Maximum nominal local increase over eight lead summaries was 3.6% and 4.1%. The one-day limit produced 429.12 with 20 wider QUAL wins.

The fortnight version gave 218 improvements over 233 starts. First five days fell to 374.49 from 391.37. Week two fell to 455.72 from 462.88. Day 14 fell to 430.24 from 434.73. Only 100 of 231 beat holding and 113 of 218 on day 14.

The wider QUAL mean over three shared launches was 823.8 versus 859.4. Minimum margin was only 0.16. A delayed input and isolated pulse worsened early Sherman Island by 8.58% and 6.84%. A coherent scale increase worsened Mallard Island by 6.03%.

## Physics

Fading the tidal readout limits phase drift but the opening impulse can overlap it. A fixed decay cannot prove a physical residence time.

## Prediction

The nominal sweep is accompanied by three early failures under input stress.

## Decision

Keep this as a working comparison. Separate the initial and oscillating changes before any recommendation.

## Limitations

Repeated development replays with historical forcing. DSM2 QUAL covers only three shared dates. Five better aligned locations and a wider set of seven are shown separately. The two additional marsh gauges carry no direct DSM2 result here. Public forecast skill remains untested.

Repeated development replays with historical forcing. DSM2 QUAL covers only three shared dates. Five better aligned locations and a wider set of seven are shown separately. The two additional marsh gauges carry no direct DSM2 result here. Public forecast skill remains untested. The six 2026 dates are known development records. The September 18 transfer is not pooled. Comparisons of point forecasts and historical hydraulic hindcasts describe matched errors, not equal information at issue.

## Reproduction

Use the study guide and pinned inputs. Preserve the case clocks, station exclusions and earlier controls. Recreate intermediate arrays in separate private scratch.

## Record history

- 2026-12-29 · Registered the method and acceptance tests before looking at its results.
- 2026-12-29 · Recorded the results and the decision. No deployed settings changed.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/river-mouth-horizons-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/river-mouth-horizons-20261229.json)
