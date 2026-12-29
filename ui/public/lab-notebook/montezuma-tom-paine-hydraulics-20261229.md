# Do Tom Paine pumps share the same water-level cutoff?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/montezuma-tom-paine-hydraulics-20261229.html) · Suisun Marsh · 2026-12-29 · completed

The model repeatedly draws down upper Tom Paine below 2 ft when the station stays higher. The discrepancy varies strongly with date, so a fixed shift is inappropriate.

## Question

Can surveyed bed, vegetation, gauge timing and actual infrastructure justify the model’s paired diversion switch?

## Method

Cross-check the archived geometry and thresholds against independent surveys, the DWR study and the earlier imagery. Compare public water levels and recorded model excursions on the original six dates.

## Measured

Raw and relative stage where supported, coverage, local depths, modeled discharge, drawdown and the scale of threshold changes.

## Results

TPP supplied 8,047 common quarter-hour water levels, TPI 8,026 and TPS 8,024. JSON and CSV agreed on each accepted reading after clock checks. No accepted series jumped by more than 1 ft between adjacent records or repeated for twelve hours.

Across six starts the TPP gauge reached 2 ft or lower 42 times, compared with 845 in the model at node 151. August 19 had 42 versus 337. September 3 had zero versus 360. October 3 had zero versus 30. November 19 had zero versus 118.

Raw root mean square stage errors in date order were 1.391, 1.796, 2.487, 0.381, 0.475 and 1.562 ft. October 3 bias was −2.312 ft. November 2 bias reversed to +0.437 ft. Removing a single extreme changed each RMSE by less than 0.002 ft, and hourly samples stayed within 0.006 ft.

In August the four modeled sources removed 0.866 million m³ against 3.142 million scheduled. In September the corresponding volumes were 1.210 and 2.633 million m³. Neither schedule nor delivery is an observed withdrawal. The alternative inlet equation changed 20 August and 307 September command steps with almost the same aggregate stage errors.

Observed TPS minus TPI head averaged −0.245 ft on October 3 and +0.005 ft on November 2. That suggests seasonal differences but cannot verify the gate state. The two assigned withdrawal nodes are 1.376 km apart along 185. The demonstrated survey uncertainty prevents inferring individual pump thresholds from the bed.

## Physics

The persistence of low bias over many samples points to a hydraulic or demand mismatch. The separate high-water bias rules out a single constant datum offset as a complete explanation.

## Prediction

These are historical, conditionally forced replays. TPP is a near-head proxy, not a co-located operating sensor. No gain claimed.

## Decision

Retain the historical forcing for comparison. Test separate demand logic, return flow at the intake and revised shallow sections with independent checks.

## Limitations

Roughness and pumping assumptions in another solver do not establish actual activation levels. No direct controller history or protected data are available.

## Reproduction

Run tp_hydro_sources.py, tp_hydro_gauges.py, tp_hydro_check.py, tp_hydro_shapes.py and tp_hydro_demand.py. Run tp_bathy.py with axes, small, more and pages in that order, then tp_sounding_check.py. Reproduce nbase and vmin, run tp_demand_clock.py for the longer November warm-up, then tp_hydro_stage.py without arguments. The original 168-hour demand table is retained for comparison.

## Record history

- 2026-12-29 · Registered before inspecting the new numerical results.
- 2026-12-29 · Specified survey windows and transect support after reading layer descriptions, before asking for soundings.
- 2026-12-29 · Kept independent station and command support separate, including the extended November source clock.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/montezuma-tom-paine-hydraulics-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/montezuma-tom-paine-hydraulics-20261229.json)
