# What if phase correction requires a coherent prior and is limited by the local tide?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/river-mouth-fadeout-20261229.html) · Bay-Delta water pathways · 2026-12-29 · completed

Multiplying the oscillation by prior agreement brought the largest loss down to 5.14% but did not pass.

## Question

Keeping the tide estimate away from slack or a weakly measured prior cycle could reduce the risk without tuning a gauge.

## Method

Compare the same time envelope using a squared variance fraction, a full 14-versus-14 coherence fraction, and a smooth bound on the proposed oscillation at the previous 25-hour standard deviation. Recompute the zero and delay controls and a full reserved-gauge mask. Repeat the ±3% scale, clock, pulse, 25-hour deletion and paired margins as before. No new station subsets.

## Measured

Use the existing six-case screen. Require finite nonnegative salt and relative transport residual under 1e-6. At least 24 matched readings per station and window. No loss above 5% in any of seven conductivity windows. Do not reduce wins over holding the last value overall or among excluded gauges. Average and median relative RMSE must not worsen overall or in week two. Check DSM2 QUAL on the three common dates at the seven nominal locations and five better matched ones, full duration and first five days. Do not recommend a physical change at the expense of any full-period win count. No hydraulic changes allowed in a salt-only trial. Follow favorable comparisons with an independent check and stress on starting data. No automatic live activation. The 17 recovered November sites and both mapped locations of two extra marsh sites are additional vetoes. Report any entry exceeding 5%.

## Results

The prior coherence option gave 426.80 µS/cm and 99 wins against holding. The capped amplitude gave 424.60 and 100. Both won 21 of 21 against QUAL.

The squared strength gave 422.46, with an excessive 5.6% change even under nominal inputs. The weekly version gave 425.69 with a largest stress increase of 5.44%.

The site worst affected by the delayed signal was again Sherman Island on October 18. The underlying 5% rule remains unchanged.

## Physics

A repeatable earlier cycle is not sufficient to identify how the next two tides line up with the starting pulse.

## Prediction

Small differences in the maximum error cannot resolve this from a fixed test matrix.

## Decision

Keep as diagnostics only. No change to the active model.

## Limitations

Repeated development replays with historical forcing. DSM2 QUAL covers only three shared dates. Five better aligned locations and a wider set of seven are shown separately. The two additional marsh gauges carry no direct DSM2 result here. Public forecast skill remains untested.

Repeated development replays with historical forcing. DSM2 QUAL covers only three shared dates. Five better aligned locations and a wider set of seven are shown separately. The two additional marsh gauges carry no direct DSM2 result here. Public forecast skill remains untested. The six 2026 dates are known development records. The September 18 transfer is not pooled. Comparisons of point forecasts and historical hydraulic hindcasts describe matched errors, not equal information at issue.

## Reproduction

Use the study guide and pinned inputs. Preserve the case clocks, station exclusions and earlier controls. Recreate intermediate arrays in separate private scratch.

## Record history

- 2026-12-29 · Registered the method and acceptance tests before looking at its results.
- 2026-12-29 · Recorded the results and the decision. No deployed settings changed.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/river-mouth-fadeout-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/river-mouth-fadeout-20261229.json)
