# What remains after isolating an initial water-mass correction from a longer-lived tide estimate?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/river-mouth-balance-20261229.html) · Bay-Delta water pathways · 2026-12-29 · completed

The research readout passed the local development screen and won 21 of 21 wider comparisons. Removing all prior estimates at the reserved gauges leaves 15 of 21.

## Question

The 25-hour average and the last filtered measurement are not independent of a subsequent 25-hour estimate. Retain one response per averaging interval and test the limit where the shorter and longer methods never overlap.

## Method

Apply the fixed two-lunar-day exclusion with immediate onset versus a further lunar-day ramp. Replace the exponential multiplier with a half-cosine window for comparison. Compare each method with the point-free field, the reserved-gauge alternative, the complete seven-window station screen, instrument variations and paired margins. No further tuning to this development set.

## Measured

Use the existing six-case screen. Require finite nonnegative salt and relative transport residual under 1e-6. At least 24 matched readings per station and window. No loss above 5% in any of seven conductivity windows. Do not reduce wins over holding the last value overall or among excluded gauges. Average and median relative RMSE must not worsen overall or in week two. Check DSM2 QUAL on the three common dates at the seven nominal locations and five better matched ones, full duration and first five days. Do not recommend a physical change at the expense of any full-period win count. No hydraulic changes allowed in a salt-only trial. Follow favorable comparisons with an independent check and stress on starting data. No automatic live activation. The 17 recovered November sites and both mapped locations of two extra marsh sites are additional vetoes. Report any entry exceeding 5%.

## Results

The method leaves the extra oscillation off for two lunar days and raises it over the next lunar day. Across six starts mean station error fell from 433.93 to 424.57 µS/cm, with 216 improvements out of 233. Day 14 fell from 434.73 to 430.24. The last reading won most of the 231 matched comparisons. Sturgeon won 100, up from 96, and 113 of 218 on day 14, unchanged.

The strictly physical arm averaged 431.81. The masked readout gave 428.62. The readout using every available prior compared with QUAL at 585.49 versus 616.17 in 15 strict comparisons and 828.30 versus 859.41 in the wider 21. On the first five days it won 20 at 816.12 versus 860.91. On week two it won 18.

The smallest full-period win was 0.11 at Prisoners Point on October 18. Only 19 advantages exceeded 1%. All nominal signs survived the separate scale and clock checks and deleting any one 25-hour block. With the previous day unavailable, 19 wins survived. The highest individual increase was 4.9842% at Sherman Island in a delayed-input test.

A smooth half-cosine gave 424.56, immediate onset after the exclusion gave 424.40 and retaining only mutually supported increments gave 424.64. The historical 29-day lookup found three older values missing from the original hold table. Only one entered the full comparison. The separate support file uses exactly the original seven-day eligibility.

## Physics

An adjustment at a meter is distinct from movement of salt between branches. The physical water still has 15 of 21 nominal wins and contributes no adjustment at uninstrumented locations.

## Prediction

This is a repeated development comparison on three shared QUAL launches with observed hydraulic boundaries. Only 19 of 21 remain under the hardest input outage. Several supplementary records worsen slightly under the physical clock itself.

## Decision

Retain the linear transition as a fixed research candidate for independent evaluation. No release, change to the transported solution, or surface-wide claim follows.

## Limitations

Repeated development replays with historical forcing. DSM2 QUAL covers only three shared dates. Five better aligned locations and a wider set of seven are shown separately. The two additional marsh gauges carry no direct DSM2 result here. Public forecast skill remains untested.

Repeated development replays with historical forcing. DSM2 QUAL covers only three shared dates. Five better aligned locations and a wider set of seven are shown separately. The two additional marsh gauges carry no direct DSM2 result here. Public forecast skill remains untested. The six 2026 dates are known development records. The September 18 transfer is not pooled. Comparisons of point forecasts and historical hydraulic hindcasts describe matched errors, not equal information at issue.

## Reproduction

Use the study guide and pinned inputs. Preserve the case clocks, station exclusions and earlier controls. Recreate intermediate arrays in separate private scratch.

## Record history

- 2026-12-29 · Registered the method and acceptance tests before looking at its results.
- 2026-12-29 · Recorded the results and the decision. No deployed settings changed.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/river-mouth-balance-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/river-mouth-balance-20261229.json)
