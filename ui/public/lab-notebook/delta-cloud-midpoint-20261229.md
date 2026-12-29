# Can time centering generalize the diffusion improvement?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/delta-cloud-midpoint-20261229.html) · Bay-Delta water pathways · 2026-12-29 · completed

Sharing exchange between the start and end of a step passed the first local screen.

## Question

Making diffusion depend on concentration after the flow update alone may create a time bias when current changes sign.

## Method

Use equal old and new concentration weights in a conservative theta method, including the explicit half of the face flow in the Courant limit. Compare the ordinary, explicit and refined clock choices and a more damping two-thirds implicit alternative. Use one uniform rule for all cells and in both flow directions. Keep the remapped coefficients and geographic weights out of this test. Check the two-cell decay solution and exact conservation.

## Measured

Use the existing six-case screen. Require finite nonnegative salt and relative transport residual under 1e-6. At least 24 matched readings per station and window. No loss above 5% in any of seven conductivity windows. Do not reduce wins over holding the last value overall or among excluded gauges. Average and median relative RMSE must not worsen overall or in week two. Check DSM2 QUAL on the three common dates at the seven nominal locations and five better matched ones, full duration and first five days. Do not recommend a physical change at the expense of any full-period win count. No hydraulic changes allowed in a salt-only trial. Follow favorable comparisons with an independent check and stress on starting data. No automatic live activation. The 17 recovered November sites and both mapped locations of two extra marsh sites are additional vetoes. Report any entry exceeding 5%.

## Results

Equal weights used 139,397 steps and gave 433.58 µS/cm, 12 of 15 close DSM2 wins and 15 of 21 wider wins. Two-thirds on the later concentration used 106,429 steps at 433.33 and won 13 of 15 and 15 of 21.

Both won against holding in only 96 of 231 cases. Largest original stresses were 1.44% and 2.51%. Matching the explicit clock removed the benefit of centering.

## Physics

A single shared face flux and a positive tridiagonal solve preserve the exchange budget. The clock remains a material part of the result.

## Prediction

The added 17 measurements averaged 0.14 and 0.33 µS/cm worse. These results require another start and altered inputs.

## Decision

Retain both centered alternatives for a combined and perturbed restart test.

## Limitations

Repeated development replays with historical forcing. DSM2 QUAL covers only three shared dates. Five better aligned locations and a wider set of seven are shown separately. The two additional marsh gauges carry no direct DSM2 result here. Public forecast skill remains untested.

Repeated development replays with historical forcing. DSM2 QUAL covers only three shared dates. Five better aligned locations and a wider set of seven are shown separately. The two additional marsh gauges carry no direct DSM2 result here. Public forecast skill remains untested. September 18 has already been used by earlier experiments. It is disjoint from the main six, with no matched DSM2 comparison supplied here.

## Reproduction

Use the study guide and pinned inputs. Preserve the case clocks, station exclusions and earlier controls. Recreate intermediate arrays in separate private scratch.

## Record history

- 2026-12-29 · Registered the method and acceptance tests before looking at its results.
- 2026-12-29 · Recorded the results and the decision. No deployed settings changed.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/delta-cloud-midpoint-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/delta-cloud-midpoint-20261229.json)
