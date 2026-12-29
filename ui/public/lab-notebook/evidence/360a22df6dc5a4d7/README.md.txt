# Sherman Lake, December 29, 2026

**Measure the current across the open lake before changing a marsh parameter.** In six historical replays, shifting the apparent marsh edges between faster and slower water barely affected the net route between the Sacramento River and Donlon. At the main lake the width of the moving water could change travel time substantially. Satellite water classifications do not tell us which width actually carries the current.

This study tested proposed physics in isolation. No settings, released code, model forcing or operational forecasts changed. These results have no matched field passage observation, DSM2 run or competitive forecast comparison.

## Where to look

The [archived imagery and elevation audit](../bay_reaches_20261229/reproduce.md) compared two Sentinel scenes from August 2025, California aerial imagery, an additional USGS mosaic and the DWR 10 m grid. The [field study cited there](https://www.waterboards.ca.gov/waterrights/water_issues/programs/bay_delta/deltaflow/docs/exhibits/ccwd/spprt_docs/ccwd_burau_etal_1999.pdf) motivated separating the two opposing flows from their difference. The [state map](https://filelib.wildlife.ca.gov/Public/OSPR/WebMapping/ACP/dfg_ospr_acp2/pdfs/sensitive_sites/Archive_CompleteBackup_12282022/2-786-A.pdf) and aerial evidence suggest three northern mouths where the model has two links. A model link can combine real openings. The tests preserve both links and all five exterior ports.

| Model reach | Persistent positive water index along the axis | Median terrain elevation | Interpretation tested |
|---|---:|---:|---|
| 296 | 53.23% | −0.50 m | Intermittent fringe |
| 301 | 18.38% | +0.52 m | Vegetated or partly flooded fringe |
| 297 | 99.39% | −0.68 m | Broad open lake with a possible narrower current |
| 283 and 299 | 100% each | −5.70 and −6.30 m | Open-water controls |

The [geometry inventory](geometry.json) reproduces the earlier initial inventory, six route means and ten daily storage summaries exactly on each date. The minimal face adjustments to reconcile the single-precision records cost 1.98–2.13 parts per million of gross absolute face volume. No significant flow changed sign. The remaining maximum imbalance was below 3 × 10⁻¹¹ m³ per step.

## What water crossed the lake?

Each exterior entry has a unique label. On exit, its label and elapsed time tell us where it most recently entered and how long that passage took. Returning water gets a new label. Water already inside on the first step has its own label and unknown prior age.

The [first passage test](residence.json) used two image-flagged reaches, 296 and 301. It placed existing water in side storage without adding volume or changing a boundary discharge. The median net tagged passage change on the higher-resolution grid was **+0.00024 m³/s**, three dates up and three down. The baseline changed by 0.02973 m³/s under refinement. Draining the newest deposits first instead of mixing them changed the median net passage by +0.00019 m³/s. Neither effect was resolved.

The largest response came from the deliberate upper-bound test in 297, treating all water above the minimum volume as a side pool. The [separate shoal test](shoal.json) then replaced that assumption with measured image widths or the existing cross-section geometry. The table shows changes from the same no-storage control. A positive time means later exit for Sacramento water reaching Donlon.

| Slow water assumption in 297 | Delay at nominal 100 m | Delay at nominal 50 m | Median delay using only five fully supported dates at 50 m |
|---|---:|---:|---:|
| Entire volume above the issue minimum | 0.79 h | 1.09 h | 1.23 h |
| Only the part added by widening banks | 0.04 h | 0.05 h | 0.05 h |
| Equal-depth ribbon, strong water index, 950 m | 1.63 h | 2.18 h | 2.35 h |
| Equal-depth ribbon, positive index, 1,560 m | 0.41 h | 0.56 h | 0.60 h |
| Scene water class, 1,900 m | 0 | 0 | 0 |

The baseline changed by 0.21 hours under the last refinement. The 1,560 m test produced delays of 0.30–0.87 hours on all six dates. Faster and slower lateral exchange both reduced that median delay, to 0.32 and 0.28 hours respectively. Ordered drainage without extra mixing gave −0.19 hours, smaller than the baseline refinement change. Net passage changes with the 1,560 m ribbon switched sign. The 950 m ribbon also delayed the reverse route by 6.99 hours, against 4.33 hours of baseline refinement sensitivity. These are sensitivities to assumed flow concentration. They are not observed travel times.

On the last issue 40 of 3,985 water states exceeded the largest archived 297 volume. That excess remained mobile. The five-date comparison excludes that issue altogether. The 396 routing trials include repeated controls and 66 combinations per resolution in each study. The maximum source-volume discrepancy was below 2.3 × 10⁻¹⁴ relative. See the [numerical checks](checks.txt).

**Next observation.** A useful survey would pair time-synchronized current profiles and depth across the five open-water transects at −121.795° longitude with outflow observations at the ports. Include both tidal directions and slack water. The specific question is whether the shallow edges carry much water, drain preferentially or remain almost isolated. The present tests cannot choose a width from the satellite colors.

## Does the laboratory support slow-bank physics?

We also tested six rough-bank series from [H. B. Fischer’s 1966 physical flume](https://doi.org/10.7907/8D5C-BV11), using the archived [published observations and limitations](../bay_fischer_lab_20261229/methods.md). A smaller cumulative distance means a closer match to the distribution of tracer arrival times. It penalizes errors across the pulse. Peak error examines the single highest sampled concentration.

| Propagation law | Median cumulative distance | Median absolute peak error | Series closer than bulk |
|---|---:|---:|---:|
| Existing bulk coefficient | 1.80 s | 7.5 s | Reference |
| Symmetric slow bank | 1.41 s | 1.5 s | 4/6 |
| Steady equivalent of that bank | 1.26 s | 5.5 s | 6/6 |
| Steady law from velocity variance and symmetric relaxation | 1.15 s | 5.5 s | 6/6 |
| Moving bank at half mean speed | 2.38 s | 1.0 s | 1/6 |

The [first transfer](pulse.json) reconstructed a negative mobile tail in five of six nominal first-mode tests. Those failed the physics check. The symmetric alternative passed all numerical controls and reproduced both bank-versus-center contrasts in five series. It beat its own steady equivalent on cumulative distance only in series 3200. It lost to bulk in 2800 and 2900.

The [moving-bank follow-up](moving.json) removed the negative-tail problem. The fastest bank got all six probe patterns right but missed the peak by 12.5 s in the median. No explicit two-speed rule beat its steady equivalent on enough curves. Retain the variance-based steady estimate for further independent testing. The mean speed was partly inferred from tracer travel and the distance groups were separate injections. There is no basis for transferring a fitted coefficient or claiming forecast skill.

See [replay instructions and equations](reproduce.md), [input identities](inputs.json) and the five dated laboratory notebook records for the registered questions and decisions.
