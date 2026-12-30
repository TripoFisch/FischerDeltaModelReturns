# What does the active tidal pool actually store for the same bank levels?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/mccormack-live-pool-20261230.html) · Whole-system quality assessment · 2026-12-30 · completed

With the same upstream level on every connection, the active tidal pool and the isolated two-dimensional model both show considerably more inundation than the photograph shows open water. Changing how volume is tabulated cannot account for the full discrepancy.

## Question

The public configuration represents McCormack-Williamson as one tidal pool. Does its stage-storage curve conserve surveyed volume, and does the active opening law give a substantially different footprint from the isolated two-dimensional control?

## Method

Read the production pool definitions and exactly reproduce their coefficients, storage and levels without editing the region. Audit all breakpoints and intermediate levels against direct integration of the archived cell elevations. Check the relationship of the public display contour and hydraulic supports. Distinguish area, volume and level. Do not assume the display and hydraulic curve have the same purpose.

If available, drive the isolated production pool with the same measured BEN level at every opening and from the same starting stage as the 2-D control. Use the actual node links, openings and storage rule. Check water budget against the step-weighted sum of the opening flows and compare two step sizes. Do not substitute empirical losses, change datum or truncate the model to the photograph. Use the archived February pass only and compare peak and window statistics as checks, not additional target observations.

Use the full cell terrain to translate the modelled pool elevation to visible-area proxies, with a same-volume comparison and an explicit fixed shoreline control. Retain both outcomes if they disagree. If a material curve defect appears, register an independent test on other pools before recommending a correction. Do not release an alternative from this one test.

## Measured

Storage and surface errors, flow closure, active openings, peak and pass levels and areas, map confusion counts and sensitivities.

## Results

The regional reader connected eight weirs to nodes 258, 260 and 449. Using the reader's minimum basin area and normal solver tolerance, the isolated pool held 5.973 million m³ at 1.873 m at the February 22 overpass. The corresponding two-dimensional control held 5.903 million m³. Peak storage in the pool was 17.271 million m³.

Using the pool level or allocating the same volume to the surveyed terrain put water in 621 of 627 cells. The satellite showed 412 majority-water cells. Both calculations added 209 cells and missed none. The configured 1.46 m contour disagreed on 154 cells and the separate static shoreline on 111. These are cell counts, not a test of individual animated markers.

Through 1,115 elevation checks the largest table-volume discrepancy was 20,196 m³. At 1.46 m the table stored 3,533,165 m³ versus 3,518,792 m³ by summing water depth in each surveyed cell. At 1.55 m the table surface area was 5.700 km² compared with 5.699 km² directly from the cells.

Halving the 300 s step changed estimated volume at the pass by 1.05 m³. Accumulated water imbalance stayed below 0.002 m³ in both runs. Peak flow at node 449 did move from 3.47 to 2.96 m³/s. The output reproduced twice. Tighter numerical tolerances failed on both preliminary trials, addressed separately.

## Physics

Water conservation and survey table accuracy are separate from the question of where the actual water was. The initial level was 1.3716 m to match the isolated block. The archive assumes 0 ft NAVD88 at BEN. Applying one gauge to all openings removes actual river gradients.

## Prediction

This uses the installed pool and opening definitions in isolation. It does not score a coupled prediction or identify what happened beneath vegetation.

## Decision

Keep the active configuration. Check the equal-level convergence failure separately and test alternative survey-table construction across all available survey types before considering a change.

## Limitations

Prescribing an upstream gauge at all connections cannot reproduce the real gradients in the full network. A camera labels visible water, not every wet cell. This is a controlled comparison of active physics, not a hindcast score.

## Reproduction

Use the measured-stage input directories and add the mccormack_cover_20261230 and mccormack_stage_envelope_20261230 directories to the earlier study's Python search path. Run python tools/validation/mccormack_live_pool_20261230/pool.py ARCHIVE SUPPORT. Compare with pool.json.

The curve rows give level in metres, interpolated and reference area in m², then integrated and reference volume in m³. The fixed shoreline hash and survey, pool and stage hashes are included.

## Record history

- 2026-12-30 · Recorded controls, acceptance criteria and exclusions before inspecting the new test results.
- 2026-12-30 · An initial direct table import omitted the production 1 m² minimum area and was refused. Reproduced the driver conversion. A 1e-8 convergence trial failed at step 5838 and a 1e-6 trial at step 5840. Used the existing 1e-4 operated default for both accepted steps.
- 2026-12-30 · Replicated the default controls after adding optional convergence diagnostics. No course of gate settings was changed in the installed region.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/mccormack-live-pool-20261230.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/mccormack-live-pool-20261230.json)
