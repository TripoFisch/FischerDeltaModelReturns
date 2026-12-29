# Can the measured Carquinez constriction restore the lost tide?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/strait-strait-bed-20261229.html) · Bay and coastal interfaces · 2026-12-29 · completed

The measured profile of western Carquinez moved Port Chicago closer to the observed tide in both years.

## Question

Does replacing a wide shallow profile by the actual narrower and deeper channel recover the tidal amplitude?

## Method

The previous survey shows a strong depth mismatch west of the bend. On top of the extended shallow-bank control, replace only the west and east Carquinez submerged profiles using the average water distribution in seven equal-length transects. Approximate width as a measured cumulative depth distribution with at most 100 interior quantiles. Preserve width at San Francisco mean sea level to numerical precision, cross-sectional area within 1% and the schematic change in width above sea level. Retain friction, lengths and section counts.

Alternatives use the west and east strait separately, or change the two strait lengths along with both submerged profiles. These geometry tests compare with the 56-line extended control. No gain from choosing a water-level-dependent station shift is allowed.

## Measured

Use the 12 seasonal forecasts and 10 December SFBOFS starts, public DWR hourly flows on the fixed UTC−8 interpretation, and native solver from the corridor experiment. Retain 96 hours of spinup, Point Reyes offset, 56-term astronomical San Francisco boundary, Port Chicago local MLLW conversion and the original masked support. Keep 900 s and 450 s steps. The rare additional DWR daylight alternative already tested separately does not qualify as a new year. Port Chicago acceptance compares on the same paired timestamps as the earlier solver. No new launches or weather terms.

Require 1% or more improvement in 14-day RMSE and centered shape in each year against the specified parent, no week-two or final-day regression over 5%, positive gain with each launch deleted, no reversal when halving step, and conservation and depth checks in the original solver plan. Keep M2 magnitude and lag, absolute error and bias as independent diagnostics. No promotion before winning against the station fit and checking more seasons. Retain all cases with missing data or numerical failures.

## Results

West alone reduced 14-day error from 14.07 to 11.89 cm in 2023 and from 14.60 to 13.74 cm in 2024. East alone gave 12.27 and 13.34 cm.

Both profiles together brought the amplitude to about 94% and 93% of the observed tide, but moved the peak about 18 minutes early. Removing one 2024 start reversed the small gain in overall error.

## Physics

The submerged width distribution changes wave speed and friction. Neither a transect nor a measured mean depth resolves the flow in adjacent shallow water.

## Prediction

The individual replacements passed the hydraulic checks. The joint treatment at the original travel distance failed the stability requirement across starts.

## Decision

Advance the single-section treatments as controls for joint tests of geometry and travel time.

## Limitations

The section widths are estimates from mapped depths. Submerged geometry, channel length and perimeter do not determine the unknown historical roughness or additional storage above the shoreline. These dates have already been used in the corridor study.

Historical measurements can have been revised. First receipt is unverified. No deployment.

## Reproduction

Use the supplementary replay guide with the original station, terrain and forecast receipts. Check paired support and timing in the registered plan before reading the reported comparisons.

## Record history

- 2026-12-29 · Registered hypotheses, calendar and acceptance rules before the calculation.
- 2026-12-29 · Advance the single-section treatments as controls for joint tests of geometry and travel time.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/strait-strait-bed-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/strait-strait-bed-20261229.json)
