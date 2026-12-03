# Bay–Delta crossing currents

A replay of the 3 December 2026 18:15 UTC Delta issue and regional publication `20261203T1815Z.r2` exposed a fault in the conversion from crossing discharge to nodal currents. At 08:00 UTC on 26 November, the published Bay field had a speed of 24.865 m/s at node 1873 (−122.05527°, 38.17900°). The corresponding SFBOFS node had 0.151 m/s.

## Diagnosis

On the original 8,429-node mesh before the coast cut, the search within 400 m of a DSM2 crossing opened shoreline faces on both banks of narrow sloughs. Channel 462 received nine faces with opposed normals. The potential-flow finite-element solve imposed discharge at those faces, but averaging its triangle gradients to nodes lost most of the prescribed normal discharge. A unit source at 462 registered only 0.032 m³/s in that crossing's nodal flux. The original 25-crossing response matrix had a 2-norm condition number of 324.99.

At the peak hour the raw 462 flow was +120.704 m³/s and its target was −241.524 m³/s, positive from Delta to Bay. To match that difference, the dense solve applied −19,797 m³/s through 462 and +18,073 m³/s through 478. The former alone contributed 28.07 m/s at original node 1874 before cancellations. The reconstructed sum there was (+24.714, −0.301) m/s. These results follow from the original geometry, DSM2 flows and SFBOFS fields. They require no change to the sign convention of either model.

## Correction

Configured channel-mouth faces stay open. Each other crossing opens its closest shoreline segment within its assigned part of the boundary. The hourly solver spreads the actual discharge residual over each crossing's wetted section, solves the depth-weighted potential on that hour's water depth, and calculates the sea discharge from the reactions at the open-boundary nodes. After interpolation to nodes, a sparse constrained solve recovers the prescribed normal speeds on inlet and sea faces and zero added normal flow on each land face. Interior nodal currents come from the potential driven by the physical residuals. Dry vertices carry no added velocity. A triangle with two wet vertices transmits flow along their edge using the integrated positive depth in its wet area. A triangle with fewer wet vertices connects no pair of potential unknowns. Each forced crossing needs a wet path to an open sea face. The runner records an error for an unreachable, dry or unrepresented crossing with nonzero requested discharge.

## Archived field and parcel replay

Both replay days retained 25 crossings on 36 handoff faces. Measurements below refer to depth-mean velocity. For each of the three triangles incident on node 1873, the compiled parcel engine loaded the encoded day file and moved a parcel for 0.01 s from its centroid with zero diffusion.

| UTC event | SFBOFS node, m/s | Published node, m/s | Revised node, m/s | Published parcels, m/s | Revised parcels, m/s |
| --- | ---: | ---: | ---: | --- | --- |
| 19 Nov 22:00 | 0.096 | 9.660 | 0.281 | 8.699, 8.952, 7.546 | 0.241, 0.239, 0.215 |
| 26 Nov 08:00 | 0.151 | 24.865 | 0.461 | 22.396, 23.101, 19.416 | 0.388, 0.391, 0.347 |

Across the 26 November day, the largest added speed was 1.662 m/s. Maximum speed on the full mesh was 2.017 m/s, compared with 2.004 m/s in SFBOFS. Across 600 crossing-hours the largest discharge mismatch was 0.000531 m³/s before file packing. After decoding the i16 day file and rounded geometry the maximum was 1.8105 m³/s at channel 434, 04:00 UTC, with 5,285.320 m³/s reconstructed against a target of 5,287.131 m³/s (0.03424%). Before packing, the largest difference between added sea discharge and added inflow was 0.01005 m³/s and the largest added discharge at any land face was 0.000245 m³/s.

The coastal consumer ran eight archived ROMS source times on six segments using revised Bay fluxes. Its largest crossing mismatch before packing was 0.00455 m³/s. On this runner, one timed 24-hour call to `bay.correct_outflow` with inputs in memory took 3.93 s for the old implementation and 1.33 s for the revision. Each call included reading the Delta field files. This single-day timing does not measure a full publication cycle.

These checks establish the repair of the numerical artifact and preservation of the crossing budgets. Independent observations in the affected slough are still needed to evaluate current accuracy. The particle runs measure local exposure only.

## Reproduction

Run from the repository with its compiled Python extension and production Python dependencies available. Each replay creates a fresh output directory for its encoded field files and `comparison.json`.

```sh
python tools/validation/bay_crossings.py \
  regions/sf-bay-delta /srv/fdmr-data/bay/sf-bay-delta \
  /srv/fdmr-data/delta/sf-bay-delta/published/20261203T1815Z \
  /srv/fdmr-data/publish/sf-bay-delta/20261203T1815Z.r2 \
  /tmp/bay-replay-20261126 --at 2026-11-26T08:00:00+00:00 --node 1873
```
