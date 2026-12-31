# Can velocity head at three tidal forks explain where the water goes?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/fork-heads-20261231.html) · Whole-system quality assessment · 2026-12-31 · completed

Common total head cut the Sutter flow error by 0.33% and reduced 545 wrong directions to 543. Six loss formulations failed to converge near changing flows and were left unscored.

## Question

Does replacing a shared water level with a common total head and directional mixing losses correct the branch split?

## Method

Apply velocity-head adjustments at the mapped junctions into Sutter, Steamboat and Georgiana. Solve both ends of their connecting reach simultaneously and retain pressure feedback through all 553 channels. Keep the original water-level case and the reversible limit.

Test merging and outgoing velocity differences with losses assigned directly to the arm changing direction. Stop a failed five-minute step. Check the original measurements and independently recovered station records only on full completed periods.

## Measured

Root mean square error against observed discharge in m³/s and centered water level in metres. Retain the seven-site control and an additional set with new Sacramento measurements. Strong slough signs require paired level, discharge above 5 m³/s in magnitude and matching index velocity above 0.05 m/s in magnitude. Report unresolved conflicts and the same previous 25-hour means at the original times.

## Results

Static and lossless cases completed all three 14-day starts. All 18 lossy trials stopped. The primary scattering case failed at steps 431, 1,000 and 124 respectively. The convergence table records every stop and its pressure residual. No partial period was scored.

Reversible flow lowered Sutter error from 37.052 to 36.931 m³/s, behind DSM2 at 33.249. Strong errors fell from 200 to 198 in October while November stayed at 345. On the original October conflicts the average 25-hour Sutter shortfall eased from 13.09 to 12.71 m³/s.

Steamboat improved from 22.471 to 22.214 m³/s and from 10.44 to 10.33 cm. Below Georgiana the older discharge check improved from 48.327 to 47.946 m³/s and the additional stage check from 8.46 to 8.30 cm. Above the Cross Channel, discharge error worsened from 35.100 to 35.660 m³/s.

The equal-level identity was exact. The pressure perturbation in the lossless case peaked at 2.02 cm. Its largest absolute continuity residual stayed below 0.0000001 m³/s.

## Physics

The direction-specific loss may change abruptly when one arm changes sign at slack. The unchanged static solution and the reversible case both converged. These outcomes identify a numerical limitation of the abrupt pressure formulation.

## Prediction

The revised head improved three dates at Sutter without beating DSM2 and it increased other main-stem errors.

## Decision

Reject the abrupt pressure changes and retain the existing forecast. Test a redistribution of the same work that approaches zero continuously at slack.

## Limitations

Reference correction, 31 December 2026. Where this study compares the 553-channel Sturgeon replay with older DSM2 channel values, the September 3, October 3 and November 2 starts use different input archives. Sturgeon used nov19-frozen and the older reference used frozen-20261204. The station times match, but those comparisons cannot establish which solver wins on common inputs. Within-Sturgeon changes and direct comparisons to gauges are unaffected.

These linear pressure responses use the existing three open development periods and share observed targets. The model provides endpoint flows but only one water volume per channel. Time-varying means approximate local section areas, as documented in the geometry amendment. The Steamboat November series has only 350 quarters and is excluded from pooling.

The repeated quarter hours are dependent and the local static head adjustment has no extra storage of its own. Momentum changes within the original reaches are already present.

## Reproduction

Apply the instructions and private inputs from fork_inflow_20261231. Include fork_heads_20261231, fork_blend_20261231 and fork_work_20261231 on PYTHONPATH. FORKS and METER are the original lab216/forks and lab216/meter, SOURCE holds the six public input pages and OUT is a new output directory. Keep the three dated open inputs from lab48 and lab49. Generate before grading.

Run test_heads.py, check_step.py NEW_CONVERGENCE_FILE, generate_heads.py FORKS OUT and grade_heads.py OUT SOURCE FORKS METER. Only the two complete modes are graded. The older and newer station comparisons are in pooled.csv and public_pooled.csv.

## Record history

- 2026-12-31 · Registered the protocol before opening new results.
- 2026-12-31 · The archived volumes are per reach. Registered reach-average dynamic areas before any pressure test.
- 2026-12-31 · Reject the abrupt pressure changes and retain the existing forecast. Test a redistribution of the same work that approaches zero continuously at slack.
- 2026-12-31 · Audited the input provenance in fork_project.py and qualified the inherited historical DSM2 reference. Original measurements and decisions are preserved.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/fork-heads-20261231.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/fork-heads-20261231.json)
