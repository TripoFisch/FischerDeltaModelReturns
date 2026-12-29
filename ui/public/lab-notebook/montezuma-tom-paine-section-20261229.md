# Separate the numerical bed from the wet channel in Tom Paine Slough

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/montezuma-tom-paine-section-20261229.html) · Suisun Marsh · 2026-12-29 · completed

Tom Paine carries substantially more cross-sectional area in the archive than the survey supports at 2 ft. There are too few surveyed bank tops to extend that conclusion to 3 ft.

## Question

How much water does the ten-foot-deep part of the archived profile actually carry?

## Method

Compare width, area and conveyance of the virtual cross sections and real transects. Use only supported banks and repeat at two map resolutions and displaced elevations.

## Measured

Native virtual-section elevations and conveyance against DWR single-beam soundings in the Tom Paine survey area.

## Results

Widths of 1 ft occur near −9 ft at all four channel 185 sites. The elevation axis alone is a poor guide. At 20, 50, 80 and 100% along the reach, 18.5%, 31.9%, 50.5% and 24.4% of the archived area wetted at 2 ft lies below the lowest measured sounding in its respective band.

At those four sites the archived sections at 2 ft have 218, 174, 252 and 244 ft² of area. The corresponding measurements give 132, 71, 49 and 129 ft². Both centerlines agree on the sign even after a ±0.10 ft survey shift. The largest contrast at 80% is about elevenfold for the geometric part of Manning conveyance.

At 3 ft no upstream 185 profile met the endpoint rule. The one supported midpoint at 189 gave 245 versus 204 ft². There were too few independent locations for a reach-wide change. Profiles near the platform and near a nominal chainage may overlap and cannot count as independent sites.

All ten archived sections match across packages. For layer 57 the available acquisition metadata indicate 2021–22 despite a conflicting class label. The geometry and attribute elevations agree within 0.01 ft. The older conflicting elevations are excluded.

## Physics

The narrow bottom of the virtual section is not the whole discrepancy. There is significant low-stage area below and alongside the shallow surveyed channel. Both the profile sampling and the relation to the hydraulic axis remain uncertain.

## Prediction

This is an independent geometry test without a time-series or forecast comparison.

## Decision

Keep released geometry unchanged. Test only resolved low-stage sections and compare storage to friction independently. Seek upper-bank profiles before extrapolating across the reach.

## Limitations

A seasonal or structural change may separate the dates. A sounding transect can miss both banks. A survey label disagrees with its date fields.

## Reproduction

Follow tp-depth-sampling.md to stage the point files and receipts. Run tp_hydro_shapes.py, tp_sounding_check.py and tp_hydro_section.py with the same geometry, packages and UTM axes. In the output, each surface lists width, area, wetted perimeter and area times hydraulic radius to the two-thirds power in US survey feet and corresponding derived units.

## Record history

- 2026-12-29 · Registered before inspecting the new numerical results.
- 2026-12-29 · Verified the submerged geometry and withheld extension beyond surveyed bank support.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/montezuma-tom-paine-section-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/montezuma-tom-paine-section-20261229.json)
