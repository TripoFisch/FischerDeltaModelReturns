# Are the ground cells, inlets and displayed pool coordinates in the same place?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/terrain-coordinate-audit-20261230.html) · Whole-system quality assessment · 2026-12-30 · completed

The optional pool builder located the McCormack-Williamson cells about 39 m west of their survey grid. Using shared survey edges recovered all 546 inundated cells and placed every newly sampled point inside them. The proposed points matched the current shoreline less often, so the existing map stays in place.

## Question

Where does use of a constant longitude scale displace survey-derived cells from the native ground grid in the Bay and other regions?

## Method

Audit every configured terrain-derived pool and ground block in the repository. Contrast the viewer seed, source centre, geometry builder and the actual face coordinate rules. Verify which uses are operational and which are only optional generators. Preserve all surveyed coordinates, receipts, solver configuration and frozen map bytes. No copying forecast data.

Compare the existing fixed grid factor to the survey rectangle rule in native code and a separate geographic calculation of residual error. Include synthetic longitude scales at other latitudes to verify portability. For a mapped pool rebuilt from ground, test the centre displacement, shifted outline and agreement with current inputs, archived sampled positions and all available opened Sentinel scenes. Keep location-only tests separate from coverage, physics and forecast skill.

Adopt a preparation fix only where there is demonstrable inconsistent use of a known survey grid and a repeatable improvement in location without changing historical data, surveyed cell counts, area or timings. Require omitted legacy inputs and surveyed bins to retain the existing interpretation. Never select a projection by optimizing image scores. Do not regenerate mapped or live water as part of the audit.

## Measured

Source scale, offsets and nearest opening faces, number of affected assets and geographic errors, old and new generation behaviour and independent sensitivity.

## Results

Audited the three ground blocks and the two configured cell sources. Only McCormack-Williamson uses terrain in the optional pool builder. The survey longitude scale is 87,176.18 m per degree there. A constant 87,700 moved cell centres 32.65 to 50.62 m by an independent geodesic check. New Hope and West of Snodgrass already use the source grid in the main publication path.

The old builder reproduced the pinned coordinates. Its outline missed six of the 546 source cell centres and differed from the source cells over 577,566 square metres. Shared integer cell edges reproduced their full 5,449,085.46 square metres to within 0.01 square metres. All 1,500 candidate points were inside.

Of the 1,500 old samples 77 were unambiguously outside. Seven lie at a boundary. Half-open cells and polygon coverage differed on three places, all boundary cases. A separately gridded sounding source kept its legacy path. Tests in four latitudes retained area, holes and fallback on stale inputs.

Static support dropped from 858 to 828 points, with fewer water returns on the eight archived images. A geometric correction alone does not establish the inundation boundary. The area printed by the old point sampler is a density-based estimate and differs from the exact cell total.

## Physics

A surveyed grid needs consistent coordinates for cell centres and corners. Whether the ground is covered by water on a given date is a separate question.

## Prediction

No changes to existing points, hydraulic areas, timing, forecast performance or issued files. Historical imagery was reused for sensitivity only.

## Decision

Advance exact grid preparation with a source-match requirement and regression tests. Withhold regeneration of the active pool mask and point archive pending separate validation of seasonality and coverage.

## Limitations

A projected terrain cell is not a measured shoreline. A standing-water classification cannot itself resolve image or survey bias.

## Reproduction

Use the archived eight-image directory and separate atlas output parent as in the flood-order study. Add both bay_marsh_residual_water_20261230 and mccormack_flood_order_20261230 to PYTHONPATH. Create a coord subfolder. Run measures.py with those arguments then boundary.py with the same arguments. Compare coord/metrics.json and the boundary report printed to standard output.

## Record history

- 2026-12-30 · Recorded controls, acceptance criteria and exclusions before inspecting the new test results.
- 2026-12-30 · Verified all survey and recorded shape tests twice. Kept less favourable image support explicit and withheld changes to existing map inputs.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/terrain-coordinate-audit-20261230.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/terrain-coordinate-audit-20261230.json)
