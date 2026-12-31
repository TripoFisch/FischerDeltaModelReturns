# Can the restored tidal basin correct both ends of Miner Slough?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/prospect-storage-20261231.html) · Whole-system quality assessment · 2026-12-31 · completed

The historical model lacked a connection to Prospect Island. A connected tidal basin cut Sutter flow error substantially and reduced false reversals. Its effect at Miner depended strongly on where and how much of the island could fill.

## Question

Would water stored on Prospect Island simultaneously slow the tide at Sutter and increase its swing below the new openings?

## Method

Inspect every pool, source and adjacent channel at the four Miner nodes before adding storage. Use the project’s 1,609 acres with two idealized openings. Retain a zero-area identity, separate north-only and south-only limits, alternate locations and half-responsive area. Solve the entire pressure response with the new water storage explicitly conserved.

Use September as a negative control, October as a transition sensitivity and November after the reported completion month. Compare all gauges with the exact prior development control and DSM2. The regional assessment predicted faster flow below the openings and slower flow above them before these measurements.

## Measured

Use exactly paired measured discharge and centered stage by quarter hour, weekly trajectory, 12.4206-hour amplitudes, strong Sutter direction conflicts, continuity, momentum, work and volume checks. The later table pools October and November where covered. The earlier rule is retained for context and the registered decision uses the later table.

## Results

The ten modeled pools had no Prospect Island. Interior Miner nodes 307 and 308 had two channel ends each, no reservoir opening, and only diversion, drainage and seepage terms. The largest continuity residual across the new cases was under 0.0000001 m³/s. Integrated volume differed by less than 0.0001 m³.

Across October and November the full immediate two-opening limit cut Sutter RMSE from 44.86 to 27.56 m³/s, below DSM2 at 40.65. Strong conflicts fell from 545 to 287. At Miner the same case increased RMSE from 93.93 to 110.45 while DSM2 scored 95.44. In October the modeled tide there grew too far, from 81 to 305 m³/s compared with 193 observed.

The upper-only limit reduced strong errors to 110, Sutter RMSE to 23.36, Miner to 60.91 and Ryer to 429.47 m³/s. Ryer had been 525.88 versus DSM2’s 507.57. Steamboat discharge worsened from 23.48 to 24.54, and centered stage and Shag discharge also worsened.

The half-responsive pair lowered Sutter to 35.13 and Miner to 64.18 m³/s but raised Steamboat's centered stage error from 10.59 to 11.14 cm. The lower-only and wider-spaced cases overshot Miner. Before the observed change in September the immediate full pair raised Miner error from 22.15 to 183.44 m³/s.

## Physics

The increased tidal storage moves the currents in the directions anticipated in the 2019 assessment. The preferred equal-area approximation is too responsive and the most effective upper-only test omits an actual opening.

## Prediction

These are perturbation tests with a newly documented feature. The earlier period strongly rejects always-on storage. No case passed every neighbor check.

## Decision

Reject immediate equal storage and the one-opening shortcuts. Check the independently proposed northern and southern areas and the finite hydraulic passages before considering a solver change.

## Limitations

Reference correction, 31 December 2026. Where this study compares the 553-channel Sturgeon replay with older DSM2 channel values, the September 3, October 3 and November 2 starts use different input archives. Sturgeon used nov19-frozen and the older reference used frozen-20261204. The station times match, but those comparisons cannot establish which solver wins on common inputs. Within-Sturgeon changes and direct comparisons to gauges are unaffected.

Only three development replays were used. October may straddle commissioning. The Steamboat pooling check for the two later starts includes October alone because of November's sparse observations. A comparison with DSM2 using these later geometry assumptions is conditional on the historical forcing. It is not like-for-like forecast skill with advance knowledge of the openings.

Restoration acreage is not the same as active hydraulic storage, and exact opening positions and activation times are uncertain. Immediate level response through a coarse point is an upper limit.

## Reproduction

Use the archived sources from fork_downstream_20261231 and fork_inflow_20261231. On top of their original paths, add fork_heads_20261231, fork_downstream_20261231 and prospect_storage_20261231 to PYTHONPATH. DOWN contains sealed fork_downstream projections and DOWN_SRC its six public pages. PUBLIC is the earlier six-page upstream source folder. Use a fresh OUT.

Run test_wet.py, generate_wet.py FORKS DOWN OUT and grade_wet.py OUT DOWN_SRC PUBLIC FORKS METER. Check receipt.json for the original graph inventory and conservation results. The plan links the California project inventory and the original federal assessment.

## Record history

- 2026-12-31 · Registered the protocol before opening new results.
- 2026-12-31 · Reject immediate equal storage and the one-opening shortcuts. Check the independently proposed northern and southern areas and the finite hydraulic passages before considering a solver change.
- 2026-12-31 · Audited the input provenance in fork_project.py and qualified the inherited historical DSM2 reference. Original measurements and decisions are preserved.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/prospect-storage-20261231.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/prospect-storage-20261231.json)
