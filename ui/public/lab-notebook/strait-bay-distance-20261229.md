# Does the length of the mapped route matter as much as the bed?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/strait-bay-distance-20261229.html) · Bay and coastal interfaces · 2026-12-29 · completed

The mapped route through San Pablo was longer, while the mapped path through the strait was shorter. Changing one distance alone could move the tide too early.

## Question

Can travel length explain why a routed tide misses the strength and phase observed at Port Chicago?

## Method

Replace all six route lengths while keeping the existing stage-area and roughness values of the extended C100C control. Separately change only the San Pablo passage length, or only the two strait lengths. Keep both tributary reaches unchanged. Compare to the unchanged extended solver.

As a cross-check, combine all six lengths with the two measured Carquinez profiles. Lengths denote the traced channel. An incoming tide may propagate by a shorter or more diffuse path through an open bay.

## Measured

Use the 12 seasonal forecasts and 10 December SFBOFS starts, public DWR hourly flows on the fixed UTC−8 interpretation, and native solver from the corridor experiment. Retain 96 hours of spinup, Point Reyes offset, 56-term astronomical San Francisco boundary, Port Chicago local MLLW conversion and the original masked support. Keep 900 s and 450 s steps. The rare additional DWR daylight alternative already tested separately does not qualify as a new year. Port Chicago acceptance compares on the same paired timestamps as the earlier solver. No new launches or weather terms.

Require 1% or more improvement in 14-day RMSE and centered shape in each year against the specified parent, no week-two or final-day regression over 5%, positive gain with each launch deleted, no reversal when halving step, and conservation and depth checks in the original solver plan. Keep M2 magnitude and lag, absolute error and bias as independent diagnostics. No promotion before winning against the station fit and checking more seasons. Retain all cases with missing data or numerical failures.

## Results

Replacing the two strait lengths without changing profiles reduced error to 12.75 and 13.96 cm, compared with 14.07 and 14.60 cm. Changing those lengths and both strait profiles advanced the tide about 28 minutes and increased error.

Three wider-area length treatments lost September 29, 2023 at both time steps when the San Pablo bank dried during startup. Their original 2023 scores remain withheld.

## Physics

The tide integrates propagation across multiple reaches. A physical route may require a gentler initialization than the reduced network did.

## Prediction

Timing improved in some cases and worsened in others. The incomplete cases cannot support a two-year comparison.

## Decision

Repeat with controlled startup and require the missing date to run without clipping.

## Limitations

The section widths are estimates from mapped depths. Submerged geometry, channel length and perimeter do not determine the unknown historical roughness or additional storage above the shoreline. These dates have already been used in the corridor study.

Historical measurements can have been revised. First receipt is unverified. No deployment.

## Reproduction

Use the supplementary replay guide with the original station, terrain and forecast receipts. Check paired support and timing in the registered plan before reading the reported comparisons.

## Record history

- 2026-12-29 · Registered hypotheses, calendar and acceptance rules before the calculation.
- 2026-12-29 · Repeat with controlled startup and require the missing date to run without clipping.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/strait-bay-distance-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/strait-bay-distance-20261229.json)
