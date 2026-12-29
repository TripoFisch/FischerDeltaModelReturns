# Does the improved inlet tide reach Port Chicago in the native solver?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/strait-corridor-20261229.html) · Bay and coastal interfaces · 2026-12-29 · completed

A better tide at the Golden Gate reached Port Chicago with a small gain. The routed tide there was still much too weak.

## Question

If we impose the reconstructed tide at the Golden Gate, does the Bay’s routed water-level forecast improve inland?

## Method

Run the repository’s native Saint-Venant solver on the previously documented C100C eight-reach experiment from the Golden Gate through San Pablo Bay and the Carquinez Strait to Suisun. Use its stage-dependent profile as control, with 5 sections per reach. Retain a second comparison on the earlier narrower cross sections. A separate arm doubles the along-channel resolution by inserting equal sections. Keep all lengths and roughnesses unchanged within each geometry.

The forcing is the tide at San Francisco fitted in 2022 plus the recent Point Reyes mean residual from the corresponding 15- or 56-term tide. The stage is evaluated at each integration time. For each boundary subtract San Francisco mean sea level after applying NOAA’s local MLLW-to-NAVD88 conversion. The only Port Chicago readings used by this solver are the observations in scoring. An explicit model implementation should be reproducible without importing the earlier campaign’s network fetches or historical scores.

## Measured

Use the same six fixed starts in each year as the weather panel, April 2, May 8, June 13, July 19, August 24, September 29 at 09 UTC. Also use the ten previously scored matched SFBOFS cycles in December 2024 for a separate first-48-hour shape comparison at Port Chicago. Those launches overlap and are already development evidence. No fresh transfer claim.

Force the two river branches with the last 25 hours of measured discharge ending an hour before issue, held throughout. Use public USGS continuous 00060 at Freeport 11447650 and Vernalis 11303500, require at least 20 distinct UTC hourly bins in each and a unique series per clock. Additional Yolo, lateral inflow, exports and wind are outside this isolated test. Reject nonfinite or nonpositive averages, no clipping. No later stage or flow. Use 96 hours of tidal spinup and 336 forecast hours for the seasonal panel. Check the end-of-step time against the imposed stage and the solver at 7.5 minutes against 15 minutes. Require finite stages, continuity at all free nodes within 0.01 m³/s, positive depth and no unresolved convergence. Report any lost support.

Score exact hourly stages at Port Chicago on the local MLLW datum, converting the local benchmark through NAVD88. Require 90% measured targets in each historical band, or 40 of 48 hours on the external panel. Retain common launch counts, RMSE, MAE, bias, within-launch centered error, M2 amplitude ratio and signed phase lag at the original native clock. Compare the previous annual 15-term boundary and the new fixed 56-term boundary, both with the same Point Reyes correction. Keep the published harmonic and the observed local-gauge 56-line reconstruction separate. Require an improvement of at least 1% in full-record absolute and centered RMSE in both years, no week-two or day-14 increase over 5%, no dependence on one launch for the full-period gain, and no sign reversal with half time step. A failure to beat the simpler local-gauge reconstruction limits any use to mechanism evidence. Do not select a geometry or change production from these previously seen windows.

## Results

With both federal flow histories available, 2023 water-level error dropped from 17.32 to 16.87 cm with 56 instead of 15 tidal terms. Federal data gaps left no full 2024 test.

On the separately registered California archive, 14-day error fell from 17.59 to 17.15 cm in 2023 and from 16.36 to 15.47 cm in 2024. These gains survived half time steps and every single-start deletion.

The improved boundary still delivered about 70% of measured semidiurnal amplitude. A narrower cross section came closer in amplitude and about half an hour early.

## Physics

A stronger boundary description cannot replace the missing dynamics of channels and shoals. Doubling the number of intervals had little effect.

## Prediction

The federal-input comparison is incomplete. Each California replay lost to the local station tide fit.

## Decision

Carry the stronger tide into hydraulic experiments and preserve both river archives as separate tests.

## Limitations

The C100C geometry is a reduced research corridor. A held pair of river inflows cannot represent the full Delta or replace flood forecasts. The solver does not use observations from inland tide stations during the run.

Historical measurements can have been revised. First receipt is unverified. No deployment.

## Reproduction

Use the supplementary replay guide with the original station, terrain and forecast receipts. Check paired support and timing in the registered plan before reading the reported comparisons.

## Record history

- 2026-12-29 · Registered hypotheses, calendar and acceptance rules before the calculation.
- 2026-12-29 · Carry the stronger tide into hydraulic experiments and preserve both river archives as separate tests.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/strait-corridor-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/strait-corridor-20261229.json)
