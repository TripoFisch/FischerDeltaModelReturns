# Can the narrower interior waterways explain the flow split through Prospect Island?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/prospect-taper-20261231.html) · Whole-system quality assessment · 2026-12-31 · completed

A narrower interior watercourse reduced Miner flow error by 65% and Sutter by 35% without removing the internal connection. All seven shapes still increased flow error at Steamboat and Shag.

## Question

Does explicit narrowing of proposed interior channels outperform the idealization that every passage is as wide as the levee opening?

## Method

Use the same unequal areas and three finite connections as the previous trial. Replace the uniform section by a linear taper from each levee opening to an interior channel. The preliminary design specifies 45 to 90 feet at the channel bottom, an invert 3 to 4 feet below NAVD88 and side slopes of 2.5 horizontal to one vertical.

Use the center of the proposed ranges as the primary test. Integrate the changing inertia and friction along the passage. Check both extremes, kinetic energy recovery, taper on outer or inner passages alone and parallel routing. Preserve the original station masks and September negative control.

## Measured

Use exactly paired measured discharge and centered stage by quarter hour, weekly trajectory, 12.4206-hour amplitudes, strong Sutter direction conflicts, continuity, momentum, work and volume checks. The later table pools October and November where covered. The earlier rule is retained for context and the registered decision uses the later table.

## Results

In the October 3 and November 2 cases, the center taper reduced Sutter flow error from 44.86 to 28.94 m³/s and Miner from 93.93 to 32.93. DSM2 scored 40.65 and 95.44. At Sutter there were 363 strong direction failures instead of 545.

Ryer flow error fell from 525.88 to 447.83 m³/s against 507.57 for DSM2. Steamboat centered level error fell from 10.59 to 10.09 cm. Its flow error rose from 23.48 to 24.49 m³/s. Shag rose from 93.85 to 94.03 and Sacramento above the Cross Channel rose from 40.74 to 47.12 m³/s.

From the wide to narrow bound, Sutter error varied from about 27 to 32 m³/s and Miner from 43 to 33. None passed both the Steamboat and Shag flow checks. The 16 and 32 point integrations agreed to one part per million.

## Physics

An opening in the levee can be much wider than the channels getting water to and from the wetland. The constriction limits the tidal prism that can pass at high speeds. The proposed design gives a physical explanation for the excessive downstream oscillation with an unconstricted aperture.

## Prediction

Both ends of the branch improved. The magnitude of the Miner improvement depends on an uncertain interior geometry and two neighboring discharge checks failed across the whole range.

## Decision

Reject for deployment. Check whether a fixed center taper transfers to additional clock-verified developments with different upstream supply.

## Limitations

Reference correction, 31 December 2026. Where this study compares the 553-channel Sturgeon replay with older DSM2 channel values, the September 3, October 3 and November 2 starts use different input archives. Sturgeon used nov19-frozen and the older reference used frozen-20261204. The station times match, but those comparisons cannot establish which solver wins on common inputs. Within-Sturgeon changes and direct comparisons to gauges are unaffected.

Only three development replays were used. October may straddle commissioning. The Steamboat pooling check for the two later starts includes October alone because of November's sparse observations. A comparison with DSM2 using these later geometry assumptions is conditional on the historical forcing. It is not like-for-like forecast skill with advance knowledge of the openings.

Construction dimensions, elevation distribution and roughness are uncertain. These are hydraulic perturbations of archived water trajectories. They do not include a new salt or temperature solution.

## Reproduction

Use the archived sources from fork_downstream_20261231 and fork_inflow_20261231. On top of their original paths, add fork_heads_20261231, fork_downstream_20261231 and prospect_storage_20261231 to PYTHONPATH. DOWN contains sealed fork_downstream projections and DOWN_SRC its six public pages. PUBLIC is the earlier six-page upstream source folder. Use a fresh OUT.

Add prospect_passage_20261231 and prospect_taper_20261231 to PYTHONPATH. Run test_taper.py, taper.py FORKS DOWN OUT, then grade_taper.py OUT DOWN_SRC PUBLIC FORKS METER. See the linked Reclamation design assessment in plan.md.

## Record history

- 2026-12-31 · Registered the protocol before opening new results.
- 2026-12-31 · Reject for deployment. Check whether a fixed center taper transfers to additional clock-verified developments with different upstream supply.
- 2026-12-31 · Audited the input provenance in fork_project.py and qualified the inherited historical DSM2 reference. Original measurements and decisions are preserved.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/prospect-taper-20261231.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/prospect-taper-20261231.json)
