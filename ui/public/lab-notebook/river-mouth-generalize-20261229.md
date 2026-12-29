# Does the nonlinear tidal estimate travel across water years?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/river-mouth-generalize-20261229.html) · Bay-Delta water pathways · 2026-12-29 · completed

The nonlinear tide correction improved 196 of 206 eligible starts across the four familiar years.

## Question

A short-period distortion of a tidal wave in a shallow river should recur beyond the four March and August clocks where the method was tested.

## Method

Keep exactly the existing quarter adjustment toward nine constituents, then add one-quarter of the seven-term nonlinear prediction defined in river_mode.py. Test ordinary USGS instantaneous discharge at all 13 sites on the 18 earlier March, May, July and September starts in 2022–24 and six development dates in 2026. With scarce 28-day support fall back to the same quarter forecast. Use separate 0 and 24 h lags. Compare against 21-day tide, quarter, holding, local daily mean and the matched original solver where possible. Give error in m³/s. Keep every site.

## Measured

Require at least 90% prior support on 21 days and 90 of the last 100, no gaps beyond 12 hours. At least 80% whole and within each scored window. Report equally weighted errors, gains, misses, sign and day 14. Require mean and median improvement, no >5% weekly or entire deterioration and check both delays, ±15 minutes and ±3% and unqualified readings. Keep event and net volume checks separate. Report harms. No promotion from repeated dates, isolated site outputs or historical forcing.

## Results

Of 234 possible nominal starts on 18 dates, 27 lacked adequate prior readings and one lacked enough targets. Adding one quarter of the nonlinear wave to the earlier reference reduced mean error from 203.53 to 188.35. The median change was −5.18. The simpler tide scored 220.35, holding the last reading 805.03 and a 25-hour constant 552.86.

The new forecast beat holding 194 times. Errors fell from 199.19 to 181.93 in 2022, 234.31 to 221.43 in 2023, 189.16 to 176.47 in 2024 and 196.54 to 179.66 in 2026.

The final day improved at 182 of 201, from 223.13 to 209.23. With a 24-hour embargo the full-period result was 208.35 to 193.31 on 204 starts. Across all measurement perturbations, delays and windows the worst relative loss was 1.47%.

## Physics

Tidal asymmetry recurred where the ordinary tide fit had left a predictable residual. A local forecast cannot identify which parts arose from branching, bathymetry or sensor position.

## Prediction

The earlier rule transferred across all four annual means and passed weekly protection.

## Decision

Retain as a site-only reference. Use the untouched calendar and the full hydraulic comparison before considering further use.

## Limitations

Site starts receive equal weight. Error is root mean square signed-discharge error in m³/s at the native gauge, without smoothing the target. These are reconstructed issue-time estimates with later USGS snapshots. Actual delivery and subsequent revisions are unknown. Sensor perturbations are sensitivity scenarios. Their outcomes are correlated and must not be counted as new forecasts. The shorter 19 November simulation ended after 332 hours.

Replayed USGS continuous discharge 00060. Later revisions and delivery times unknown. No 2025 access. Prior predictions are sealed before scores. The 2022–24 and 2026 dates were used in earlier studies. June and December of 2016 and 2020 are separate tests of this rule. No common issued external reference identified. Peak times and sign are diagnostics, not ecological thresholds.

## Reproduction

Use the study guide and pinned inputs. Preserve the case clocks, station exclusions and earlier controls. Recreate intermediate arrays in separate private scratch.

## Record history

- 2026-12-29 · Registered the method and acceptance tests before looking at its results.
- 2026-12-29 · Recorded the results and the decision. No deployed settings changed.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/river-mouth-generalize-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/river-mouth-generalize-20261229.json)
