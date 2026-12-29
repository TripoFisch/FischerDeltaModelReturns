# Can a broad reach carry several flow speeds at the same water level?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/strait-wet-profile-20261229.html) · Bay and coastal interfaces · 2026-12-29 · completed

Putting surveyed submerged profiles into five reaches exaggerated the strength of the tide at Port Chicago.

## Question

If the strait shape is corrected, do the remaining shallow banks also need their own hydraulic transport?

## Method

Use the measured average submerged profiles for reaches two through six, respecting the clipped transect on the first reach by retaining its schematic width. Preserve the original effective lengths and roughness. The first candidate uses measured compound sections with the earlier parallel upper-bank split above −1.6 m on the San Pablo and two Suisun reaches.

Alternatives keep these five replacement profiles in a single conveyance channel per reach or split the shallow reaches at −4 m. At every stage require the main and bank sections to sum to the original common width and wetted perimeter. Banks must have positive depth. A companion calculation uses the measured route length with the −1.6 m split. Compare against the earlier extended control and against replacement of just the two Carquinez profiles.

## Measured

Use the 12 seasonal forecasts and 10 December SFBOFS starts, public DWR hourly flows on the fixed UTC−8 interpretation, and native solver from the corridor experiment. Retain 96 hours of spinup, Point Reyes offset, 56-term astronomical San Francisco boundary, Port Chicago local MLLW conversion and the original masked support. Keep 900 s and 450 s steps. The rare additional DWR daylight alternative already tested separately does not qualify as a new year. Port Chicago acceptance compares on the same paired timestamps as the earlier solver. No new launches or weather terms.

Require 1% or more improvement in 14-day RMSE and centered shape in each year against the specified parent, no week-two or final-day regression over 5%, positive gain with each launch deleted, no reversal when halving step, and conservation and depth checks in the original solver plan. Keep M2 magnitude and lag, absolute error and bias as independent diagnostics. No promotion before winning against the station fit and checking more seasons. Retain all cases with missing data or numerical failures.

## Results

The two seasonal errors rose from 14.07 and 14.60 cm to 19.21 and 20.27 cm. The modeled semidiurnal swing reached 130% and 127% of the observed swing.

Removing the bank division gave 17.46 and 18.60 cm. Moving it to 4 m gave 21.40 and 22.54 cm. Using mapped lengths throughout also missed the required improvement.

## Physics

A mapped wet section can include large areas that hold water but carry little longitudinal momentum. Its active area cannot be read directly from depth alone.

## Prediction

All five-profile treatments failed the hydraulic improvement criterion.

## Decision

Reject the simultaneous substitution. Preserve the surveyed widths for independent storage and momentum tests.

## Limitations

The section widths are estimates from mapped depths. Submerged geometry, channel length and perimeter do not determine the unknown historical roughness or additional storage above the shoreline. These dates have already been used in the corridor study.

Historical measurements can have been revised. First receipt is unverified. No deployment.

## Reproduction

Use the supplementary replay guide with the original station, terrain and forecast receipts. Check paired support and timing in the registered plan before reading the reported comparisons.

## Record history

- 2026-12-29 · Registered hypotheses, calendar and acceptance rules before the calculation.
- 2026-12-29 · Reject the simultaneous substitution. Preserve the surveyed widths for independent storage and momentum tests.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/strait-wet-profile-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/strait-wet-profile-20261229.json)
