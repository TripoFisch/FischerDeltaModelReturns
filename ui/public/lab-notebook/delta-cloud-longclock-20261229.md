# Does the benefit survive consistent treatment of the week before release?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/delta-cloud-longclock-20261229.html) · Bay-Delta water pathways · 2026-12-29 · completed

Advancing the preceding week with the same exchange calculation slightly improved regional error but lost some of the nominal competitor advantage.

## Question

The successful calculations changed only the forecast clock. A concentration reaching a gauge on the first day depends on the preceding week. An abrupt change of update at release can bias both directions.

## Method

Repeat the native historical guard sequence with the alternative clock active from the start of the warmup. Compare two-thirds and analytic pair updates with a replayed explicit control. Require exact warm and output checks before using any score. First use the unchanged starting analysis algorithm. Test a fully regenerated adjustment only where the same previous observations and algorithm are available. Show withheld sites and gauge-level differences at release and the late effects.

## Measured

Use the existing six-case screen. Require finite nonnegative salt and relative transport residual under 1e-6. At least 24 matched readings per station and window. No loss above 5% in any of seven conductivity windows. Do not reduce wins over holding the last value overall or among excluded gauges. Average and median relative RMSE must not worsen overall or in week two. Check DSM2 QUAL on the three common dates at the seven nominal locations and five better matched ones, full duration and first five days. Do not recommend a physical change at the expense of any full-period win count. No hydraulic changes allowed in a salt-only trial. Follow favorable comparisons with an independent check and stress on starting data. No automatic live activation. The 17 recovered November sites and both mapped locations of two extra marsh sites are additional vetoes. Report any entry exceeding 5%.

## Results

Restart checks reproduced the original field exactly under the explicit scheme. The two-thirds alternative took 53,107 warm and 106,429 forecast substeps, against 119,626 and 240,048. Maximum absolute warm imbalance relative to starting mass was under 7.20×10⁻⁷ and maximum forecast relative residual under 4.47×10⁻⁸.

With adjustment rebuilt from earlier observations, full mean fell from 433.93 to 431.81 µS/cm. The second week fell from 462.88 to 461.30. 186 of 233 improved, 97 of 231 beat holding. The separate October and November comparisons gave 13 of 15 strict and 15 of 21 wider wins over QUAL compared with 14 and 17 for a forecast-only clock change.

The original adjustment reused on the new start gave 431.80. Rebuilding on the analytic update gave 431.90. All five adjusted variants passed the original tolerance with the worst stressed increase below 4.35%. The two-thirds rebuilt result added 0.24 µS/cm at 17 restored records.

## Physics

History and forecast use the same numerical method in this experiment. Fewer substeps are an operation count. Runtime also depends on the implicit face solve and warm reconstruction.

## Prediction

The explicit control had only 10 strict and 14 wider matches won. The continuous update gave back part of the improvement in the forecast-only trial. Direct tuning to recover those wins would be unsound.

## Decision

Retain the continuous update and the explicit restart as experimental controls. Reserve operational use for broader disjoint evidence.

## Limitations

Repeated development replays with historical forcing. DSM2 QUAL covers only three shared dates. Five better aligned locations and a wider set of seven are shown separately. The two additional marsh gauges carry no direct DSM2 result here. Public forecast skill remains untested.

Repeated development replays with historical forcing. DSM2 QUAL covers only three shared dates. Five better aligned locations and a wider set of seven are shown separately. The two additional marsh gauges carry no direct DSM2 result here. Public forecast skill remains untested. September 18 has already been used by earlier experiments. It is disjoint from the main six, with no matched DSM2 comparison supplied here.

## Reproduction

Use the study guide and pinned inputs. Preserve the case clocks, station exclusions and earlier controls. Recreate intermediate arrays in separate private scratch.

## Record history

- 2026-12-29 · Registered the method and acceptance tests before looking at its results.
- 2026-12-29 · Recorded the results and the decision. No deployed settings changed.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/delta-cloud-longclock-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/delta-cloud-longclock-20261229.json)
