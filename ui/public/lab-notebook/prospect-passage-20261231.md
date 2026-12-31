# How much water can enter and leave the two parts of Prospect Island?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/prospect-passage-20261231.html) · Whole-system quality assessment · 2026-12-31 · completed

Using the proposed northern and southern footprints improved both ends of the slough. Finite storage with the internal connection cut Sutter flow error by 37% and Miner by 10% after the observed transition. Other branches lost accuracy.

## Question

Will unequal wetland areas and momentum through two openings and the internal levee improve the upstream and downstream tide together?

## Method

Use the 2014 elevation inventory and opening dimensions, plus the 2019 proposed internal opening. At the nominal reference level this gives 1,146.95 active acres north and 223.2 south. Test the unequal areas directly, then with separate finite passages and with the internal opening linked.

Each passage conserves signed water with inertia, bed drag and an exit loss. Check the energy equation and integrated storage at every start. Test shorter and longer travel distances, wider-spaced connections, complete and subtidal-only areas. Preserve all clocks and station screens.

## Measured

Use exactly paired measured discharge and centered stage by quarter hour, weekly trajectory, 12.4206-hour amplitudes, strong Sutter direction conflicts, continuity, momentum, work and volume checks. The later table pools October and November where covered. The earlier rule is retained for context and the registered decision uses the later table.

## Results

With the internal connection, later pooled Sutter error fell from 44.86 to 28.19 m³/s and strong direction failures fell from 545 to 340. Miner fell from 93.93 to 84.33, and Ryer from 525.88 to 439.14. DSM2 scored 40.65, 95.44 and 507.57, respectively.

The coupled result improved below Georgiana from 52.34 to 48.69 m³/s. At Steamboat the stage error increased from 10.59 to 10.93 cm, Shag discharge error increased from 93.85 to 93.88 m³/s, and Sacramento above the Cross Channel rose from 40.74 to 51.59 m³/s.

Using unequal areas immediately gave 25.98 m³/s at Sutter and 62.86 at Miner. With separate finite openings these fell to 24.06 and 50.57. That calculation left 212 direction failures but worsened Steamboat discharge from 23.48 to 23.95. Ignoring the documented internal connection is not supported.

The shortest travel, complete planned footprint and wider-spaced alternatives missed the Miner comparison against DSM2. Longer passages scored 74.99 m³/s there. Subtidal-only storage helped both branches but missed the Steamboat stage test.

With connected storage applied in September, Miner error rose from 22.15 to 162.54 m³/s. Across all 24 tests the largest discrepancy in integrated volume was below 0.0001 m³ and the pressure residuals were under 0.00000001 m.

## Physics

The planned northern footprint is much larger than the southern one. Allowing water to pass directly through the full internal aperture can make the downstream oscillation too large. Connecting waterways inside the site may impose additional resistance.

## Prediction

Despite substantial conditional gains, the neighbor criteria failed and the opening date and geometry remain uncertain. The September negative control rejects applying the restored surface retrospectively.

## Decision

Do not promote. Test the independently documented interior channel sections and identify any remaining branch tradeoffs before changing the network.

## Limitations

Reference correction, 31 December 2026. Where this study compares the 553-channel Sturgeon replay with older DSM2 channel values, the September 3, October 3 and November 2 starts use different input archives. Sturgeon used nov19-frozen and the older reference used frozen-20261204. The station times match, but those comparisons cannot establish which solver wins on common inputs. Within-Sturgeon changes and direct comparisons to gauges are unaffected.

Only three development replays were used. October may straddle commissioning. The Steamboat pooling check for the two later starts includes October alone because of November's sparse observations. A comparison with DSM2 using these later geometry assumptions is conditional on the historical forcing. It is not like-for-like forecast skill with advance knowledge of the openings.

Preconstruction surveyed classes and proposed opening sections do not provide as-built bathymetry. The representative travel distance is a geometric scale. Local wetting, plants and additional waterways remain unresolved.

## Reproduction

Use the archived sources from fork_downstream_20261231 and fork_inflow_20261231. On top of their original paths, add fork_heads_20261231, fork_downstream_20261231 and prospect_storage_20261231 to PYTHONPATH. DOWN contains sealed fork_downstream projections and DOWN_SRC its six public pages. PUBLIC is the earlier six-page upstream source folder. Use a fresh OUT.

Add prospect_passage_20261231 to PYTHONPATH. Run test_passage.py, passage.py FORKS DOWN OUT and grade_passage.py OUT DOWN_SRC PUBLIC FORKS METER. Source links and the geometry assumptions are in the registered protocol.

## Record history

- 2026-12-31 · Registered the protocol before opening new results.
- 2026-12-31 · Do not promote. Test the independently documented interior channel sections and identify any remaining branch tradeoffs before changing the network.
- 2026-12-31 · Audited the input provenance in fork_project.py and qualified the inherited historical DSM2 reference. Original measurements and decisions are preserved.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/prospect-passage-20261231.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/prospect-passage-20261231.json)
