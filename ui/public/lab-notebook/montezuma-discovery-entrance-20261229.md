# Can water flow both ways at Discovery Bay’s two entrances?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/montezuma-discovery-entrance-20261229.html) · Suisun Marsh · 2026-12-29 · completed

Aerial photographs and emergency planning maps show two water routes into Discovery Bay. Simply letting both flow in both directions made the nearest conductivity comparisons worse.

## Question

Do aerial and bed measurements support two tidal entrances where the model allows return flow through only one?

## Method

Check the mouths against official maps, independent imagery and the 10 m bed grid. Compare symmetric flow, geometry-weighted conductance and conserved directional totals on the original storage curve.

## Measured

Cross sections and sensitivity, hydraulic balance, timing, salt and regional skill on matched observations.

## Results

The eastern route is broad with docks and the western route follows a narrow bend. The two entrances are visible in 2022 aerial photographs. A July 22, 2024 satellite view confirms the connected residential waterways. Neither image establishes one-way devices, operating status or submerged area. Only 23 of 44 eastern and 22 of 42 western cross sections had usable elevation coverage. Neither reached the 70% minimum for a survey-derived opening.

The archived model permits return flow only through the western entrance. Two eastern violations occurred in the September 3 control, reaching −0.162 m³/s. Giving both openings the same capacity in both directions produced 3,227 outward eastern and 3,017 outward western five-minute steps on October 3, including warm-up. Splitting the original return capacity equally gave 3,257 and 3,089. Both alternatives had one retry in six runs against five originally.

OH4, Middle River at Middle River, Old River at Bacon Island, Victoria Island and West Canal at Clifton Court Intake supplied 26 station and issue pairs. Mean conductivity error rose from 75.77 to 76.08 µS/cm for two unrestricted openings and 76.06 for shared return capacity. Across all 233 pairs it rose from 433.93 to 434.08 and 433.96.

Both alternatives beat DSM2 QUAL in 15 of 21 paired comparisons, against 14 before. Only 14 wins were stable. Holding the last reading was beaten in 95 and 96 of 231 cases respectively, against 96 originally. The full-opening treatment worsened September 3 Tom Paine by 30.2% in days one and two. Shared capacity hurt Victoria Island by 7.7% in the same lead band on November 2. Both failed the regional and local checks.

## Physics

Two visible openings support testing exchange at both ends. They do not establish the pressure loss, tide delay or effective area. Preserving the total directional capacity did not preserve the simulated water movement.

## Prediction

The extra win over DSM2 coincided with higher errors at nearby gauges and across the wider system. Neither candidate qualifies for a changed forecast.

## Decision

Reject both static replacements. Withhold the terrain-weighted arm. Test the water-level difference across the entrance, the western route and the travel time into the residential basins.

## Limitations

A modeled loss coefficient is not throat area. Unknown submerged controls and circulation within the neighborhood limit inferences.

## Reproduction

Recreate the aerial and terrain check with node197_photos.py and node197_geometry.py. Use the archived sources, positions and digests. After the undivided and minimum controls run discovery_open.py CASE oopen and ototal separately for all six dates. Use node_recheck.py network inlet-metrics vmin oopen ototal. The trace records contain signs, peaks and retry times.

## Record history

- 2026-12-29 · Registered before inspecting the new numerical results.
- 2026-12-29 · Completed two physical alternatives and all field comparisons. Terrain coverage and the station-level veto prevented further promotion tests.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/montezuma-discovery-entrance-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/montezuma-discovery-entrance-20261229.json)
