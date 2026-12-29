# Do low-flow divides stop unrealistic salt spread?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/delta-cloud-resistance-20261229.html) · Bay-Delta water pathways · 2026-12-29 · completed

A concentration divide by itself is a poor barrier to the spread of an initial error.

## Question

Two fresh channels may be close in water travel time and separated by a sharp salt jump.

## Method

Reduce hydraulic conductance across the initial conductivity front by the bounded ratio of smaller to larger concentration. Compare stationary transfer with and without local tidal damping and with an explicit zero-conductance limit. Include an inverse resistance based on the symmetric relative conductivity difference. Do not move salinity itself during weight formation.

## Measured

Use the existing six-case screen. Require finite nonnegative salt and relative transport residual under 1e-6. At least 24 matched readings per station and window. No loss above 5% in any of seven conductivity windows. Do not reduce wins over holding the last value overall or among excluded gauges. Average and median relative RMSE must not worsen overall or in week two. Check DSM2 QUAL on the three common dates at the seven nominal locations and five better matched ones, full duration and first five days. Do not recommend a physical change at the expense of any full-period win count. No hydraulic changes allowed in a salt-only trial. Follow favorable comparisons with an independent check and stress on starting data. No automatic live activation. The 17 recovered November sites and both mapped locations of two extra marsh sites are additional vetoes. Report any entry exceeding 5%.

## Results

The unrestricted ratio-weighted conductance reached 394.22 µS/cm and 127 wins over holding but had 259 station-window failures. With local leakage the two gradient resistances yielded 424.04 and 424.04, each with 27 failures.

The zero-conductance limit acted at the sensor cells only. It reached 432.92 with 204 of 233 improving and no original 5% failures. Its advantage over holding was just one additional win. It won 12 of the 15 closer and 16 of the 21 wider DSM2 comparisons.

## Physics

Matching the concentration on two sides is not evidence that their flows are connected at the right time.

## Prediction

The zero limit is a useful test of localization. It is sensitive to the sensor reading under stress.

## Decision

Reject the steady gradient-only barriers and check the zero limit independently.

## Limitations

Repeated development replays with historical forcing. DSM2 QUAL covers only three shared dates. Five better aligned locations and a wider set of seven are shown separately. The two additional marsh gauges carry no direct DSM2 result here. Public forecast skill remains untested.

Historical development dates. The prior network gain and severe local reversals have been seen. No special exceptions for a named station. No prospective or operational match and no use of protected observations.

## Reproduction

Use the study guide and pinned inputs. Preserve the case clocks, station exclusions and earlier controls. Recreate intermediate arrays in separate private scratch.

## Record history

- 2026-12-29 · Registered the method and acceptance tests before looking at its results.
- 2026-12-29 · Recorded the results and the decision. No deployed settings changed.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/delta-cloud-resistance-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/delta-cloud-resistance-20261229.json)
