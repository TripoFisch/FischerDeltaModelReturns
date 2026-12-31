# Can shear travel across branches with different depths and rough banks?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/delta-shear-alternatives-20261230.html) · Whole-system quality assessment · 2026-12-30 · completed

Two alternate vertical profiles improved Turner discharge but worsened its level and left the rising-pulse error unchanged.

## Question

Do a fixed velocity shape or the distance turbulence can travel during one tidal oscillation prevent the Sutter loss without giving up gains elsewhere?

## Method

Use only the seven station development replays from Turner and the distinct seven mapped fork sites on the three matched dates. Reproduce the original and shear controls and their unchanged scores. Preserve all measured clocks, paired support, issue holds and DSM2 comparisons from the transfer study.

First alternative uses the fixed one-seventh power velocity profile for relative depth y between zero and one. Normalize its mean to one and use the profile variance 1/63 in place of log shape variance, with the same vertical adjustment time. This eliminates estimated roughness from the inertia shape.

Second alternative uses the oscillatory mixing distance sqrt(2K/omega), limited to local hydraulic depth. Integrate the normalized logarithmic deficit in that fraction with a uniform core above it. For wet fraction f the variance of the truncated log is 2f minus f squared. Keep the earlier friction scale and use the active thickness for diffusion time. No alternative selected from performance. No intervention at named stations.

Require a better reported Turner passage and original guards in full, a reduction of Sutter RMSE versus original, and no greater than 1% harm on any other supported site relative to original. Record other losses even on a regional gain. Verify nonnegative mass and energy tests. No operational change or claimed forecast result.

## Measured

Pooled common-time RMSE, MAE, pooled and weekly support, sign conflicts on the marked rising and falling passage, relative levels, sensitivity across stations and conservation.

## Results

Across 9,293 Turner discharge pairs, RMSE fell from 43.328 to 42.902 m³/s with a power law and to 42.413 with limited penetration. The original memory treatment scored 42.421 and a retrospective hold scored 55.750.

Turner stage error rose from 9.76 cm to 9.90 and 9.95 cm. Each option still missed the direction on 145 of 278 rising quarters. Sutter discharge error rose from 37.029 to 37.080 and 37.089 m³/s.

The penetration limit affected only 83 to 87 of 553 channels. The two alternatives passed the synthetic profile limits and the original response was reproduced on the northern forks.

## Physics

The one-seventh power law constrains the spread of velocity over depth. Limiting the depth reached by turbulence changes both the spread and its response time. Neither resolves the observed directional error.

## Prediction

These historical replays contain hindsight. They cannot establish operational skill or a new competitive forecast result.

## Decision

Reject both replacements. Keep the broad gains as evidence for investigating exchange at junctions without weakening the level or direction tests.

## Limitations

Reference correction, 31 December 2026. Where this study compares the 553-channel Sturgeon replay with older DSM2 channel values, the September 3, October 3 and November 2 starts use different input archives. Sturgeon used nov19-frozen and the older reference used frozen-20261204. The station times match, but those comparisons cannot establish which solver wins on common inputs. Within-Sturgeon changes and direct comparisons to gauges are unaffected.

These are competing idealized physics for real flows that are not vertically resolved in these observations. Sections and forcing contain hindsight. No data outside open development windows.

## Reproduction

Use the repeat commands in tools/validation/delta_shear_transfer_20261230/README.md. Only the original development dates are needed.

## Record history

- 2026-12-30 · Recorded controls, acceptance criteria and exclusions before inspecting the new test results.
- 2026-12-30 · Repeated all seven dates and checked both station groups before ruling out deployment.
- 2026-12-31 · Audited the input provenance in fork_project.py and qualified the inherited historical DSM2 reference. Original measurements and decisions are preserved.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/delta-shear-alternatives-20261230.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/delta-shear-alternatives-20261230.json)
