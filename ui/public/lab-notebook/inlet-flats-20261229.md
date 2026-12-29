# Which real shallow-water paths did the deep-channel approximation lose?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/inlet-flats-20261229.html) · Bay and coastal interfaces · 2026-12-29 · completed

One pressure cell was assigned a flat with seven surrounding water connections. Only one opening carried flow in the deep grid.

## Question

In Storm Pia a 100 m mobile cell was assigned more than seven square kilometres of mean water area. The 40 m edge carries every change in that storage. How many passages exist at actual tidal levels?

## Method

Rebuild every assigned 20 m land and water parcel from the original 2019 survey for both the 200 m and 100 m grids. Require the original active plan area, total volume and individual mobile ownership at mean water and the supplied high and low limits to match the archived arrays. Locate the leading scored face for ordinary conditions and Pia separately at both resolutions. For each of the two neighboring owners report the footprint, core volume, stage-area curve and largest distance from its mobile block. Check individual constituent passages on the bed and map the largest owner with neighboring competing connections.

Repeat the physical connectivity calculation through the original connected core at 3 m below NAP, and connected water at −2, −1.5, −1, −0.5, 0 and +1.5 m NAP. For the fixed footprint of every identified owner compare actual edge contact width and bed-integrated opening with neighboring owners, separating contacts to another submerged core pixel from shallow edges skipped by the old momentum law. Use only submerged connections on the same connected water mask. An alternate shallow path must be physically contiguous. The nominal wet width or area cannot serve as measured discharge.

## Measured

Reject a reconstruction that cannot reproduce the original per-cell curves or core areas. Require agreement within 1 m³ on the control volume sum and 0.1 m³ per cell. Identify a material missing-area mechanism only if the mapped mean-water interface exceeds the active connection by at least fivefold in both ordinary grids. Preserve the storm comparison independently.

## Results

At 100 m grid spacing the assigned water extended 3.54 km from its owner. At mean tide the surrounding contacts offered 11,874 m² in cross-section. The deep model used just 122.6 m². Even at −2 m NAP four neighbouring regions remained in contact.

The ordinary mean-level area ratio was 96.85 on the finer mesh and 24.27 on the coarser mesh. Rebuilding all 61 volumes produced zero discrepancy in each cell at either spacing.

## Physics

The map identifies potential paths through wet shallow water. A perimeter cannot directly determine discharge or travel time.

## Prediction

The reconstruction does not compare model stages against new measurements.

## Decision

Test separate mechanisms for water reaching and leaving the flats. Retain every surveyed storage volume.

## Limitations

Depth samples do not resolve the true bed between observations. A mean-depth aperture to the next storage owner could lead to another dead end, and its hydraulically efficient width is unknown. No extra volume or water crossing is inferred without a model.

A physical model test cannot authorize an operational change. No deployment.

## Reproduction

Run quickcheck.py for the compact numerical audit, then use the linked replay guide for the complete computation. The input index distinguishes historical publications, station files and code identities.

## Record history

- 2026-12-29 · Registered hypotheses, calendar and acceptance rules before the calculation.
- 2026-12-29 · Test separate mechanisms for water reaching and leaving the flats. Retain every surveyed storage volume.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/inlet-flats-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/inlet-flats-20261229.json)
