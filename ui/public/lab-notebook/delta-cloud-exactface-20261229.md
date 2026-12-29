# Can a local diffusion time predict the best clock without choosing a global fraction?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/delta-cloud-exactface-20261229.html) · Bay-Delta water pathways · 2026-12-29 · completed

A local exponential exchange rule recovered most of the benefit without choosing a universal time weight.

## Question

In an isolated volume pair the concentration difference decays exponentially. The exact time-average of the exchange is known. A global theta cannot match both very short and very long relaxation times.

## Method

Use r equal to exchange times duration times the two reciprocal volumes added. Weight the later difference by 1/(1−exp(−r))−1/r. Use the midpoint wet volumes, a Taylor limit at zero and the centered stability clock. Use one common implicit tridiagonal solution, with only the complementary explicit flux. Verify local two-cell decay, including an isolated zero, tiny and stiff exchange. Compare against centered and two-thirds clocks, both original and combined issue state.

## Measured

Use the existing six-case screen. Require finite nonnegative salt and relative transport residual under 1e-6. At least 24 matched readings per station and window. No loss above 5% in any of seven conductivity windows. Do not reduce wins over holding the last value overall or among excluded gauges. Average and median relative RMSE must not worsen overall or in week two. Check DSM2 QUAL on the three common dates at the seven nominal locations and five better matched ones, full duration and first five days. Do not recommend a physical change at the expense of any full-period win count. No hydraulic changes allowed in a salt-only trial. Follow favorable comparisons with an independent check and stress on starting data. No automatic live activation. The 17 recovered November sites and both mapped locations of two extra marsh sites are additional vetoes. Report any entry exceeding 5%.

## Results

The isolated pair recovered analytic contrast decay to within 10⁻¹³ over zero, very small and stiff exchanges. The full network with the minimal stable step count used 111,594 updates and gave 433.38 against 433.93 µS/cm.

With the earlier field it gave 432.31 and 192 improvements, 14 of 15 and 17 of 21 DSM2 wins. The additional September comparison gave 490.31 versus 493.88 and 38 improvements.

## Physics

The formula is exact for two isolated volumes. Fluxes through multiple branches and changing water volume remain an approximation.

## Prediction

The matched field screen passed and the supplemental November mean worsened by 0.25 µS/cm.

## Decision

Keep the analytic treatment as an alternative for the input and warm-up tests.

## Limitations

Repeated development replays with historical forcing. DSM2 QUAL covers only three shared dates. Five better aligned locations and a wider set of seven are shown separately. The two additional marsh gauges carry no direct DSM2 result here. Public forecast skill remains untested. September 18 has already been used by earlier experiments. It is disjoint from the main six, with no matched DSM2 comparison supplied here.

Repeated development replays with historical forcing. DSM2 QUAL covers only three shared dates. Five better aligned locations and a wider set of seven are shown separately. The two additional marsh gauges carry no direct DSM2 result here. Public forecast skill remains untested. September 18 has already been used by earlier experiments. It is disjoint from the main six, with no matched DSM2 comparison supplied here.

## Reproduction

Use the study guide and pinned inputs. Preserve the case clocks, station exclusions and earlier controls. Recreate intermediate arrays in separate private scratch.

## Record history

- 2026-12-29 · Registered the method and acceptance tests before looking at its results.
- 2026-12-29 · Recorded the results and the decision. No deployed settings changed.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/delta-cloud-exactface-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/delta-cloud-exactface-20261229.json)
