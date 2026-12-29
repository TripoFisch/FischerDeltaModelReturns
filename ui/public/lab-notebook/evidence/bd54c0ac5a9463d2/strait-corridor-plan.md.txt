# Does the improved inlet tide reach Port Chicago in the native solver?

If we impose the reconstructed tide at the Golden Gate, does the Bay’s routed water-level forecast improve inland?

## Design

Run the repository’s native Saint-Venant solver on the previously documented C100C eight-reach experiment from the Golden Gate through San Pablo Bay and the Carquinez Strait to Suisun. Use its stage-dependent profile as control, with 5 sections per reach. Retain a second comparison on the earlier narrower cross sections. A separate arm doubles the along-channel resolution by inserting equal sections. Keep all lengths and roughnesses unchanged within each geometry.

The forcing is the tide at San Francisco fitted in 2022 plus the recent Point Reyes mean residual from the corresponding 15- or 56-term tide. The stage is evaluated at each integration time. For each boundary subtract San Francisco mean sea level after applying NOAA’s local MLLW-to-NAVD88 conversion. The only Port Chicago readings used by this solver are the observations in scoring. An explicit model implementation should be reproducible without importing the earlier campaign’s network fetches or historical scores.

## Evidence and decision

Use the same six fixed starts in each year as the weather panel, April 2, May 8, June 13, July 19, August 24, September 29 at 09 UTC. Also use the ten previously scored matched SFBOFS cycles in December 2024 for a separate first-48-hour shape comparison at Port Chicago. Those launches overlap and are already development evidence. No fresh transfer claim.

Force the two river branches with the last 25 hours of measured discharge ending an hour before issue, held throughout. Use public USGS continuous 00060 at Freeport 11447650 and Vernalis 11303500, require at least 20 distinct UTC hourly bins in each and a unique series per clock. Additional Yolo, lateral inflow, exports and wind are outside this isolated test. Reject nonfinite or nonpositive averages, no clipping. No later stage or flow. Use 96 hours of tidal spinup and 336 forecast hours for the seasonal panel. Check the end-of-step time against the imposed stage and the solver at 7.5 minutes against 15 minutes. Require finite stages, continuity at all free nodes within 0.01 m³/s, positive depth and no unresolved convergence. Report any lost support.

Score exact hourly stages at Port Chicago on the local MLLW datum, converting the local benchmark through NAVD88. Require 90% measured targets in each historical band, or 40 of 48 hours on the external panel. Retain common launch counts, RMSE, MAE, bias, within-launch centered error, M2 amplitude ratio and signed phase lag at the original native clock. Compare the previous annual 15-term boundary and the new fixed 56-term boundary, both with the same Point Reyes correction. Keep the published harmonic and the observed local-gauge 56-line reconstruction separate. Require an improvement of at least 1% in full-record absolute and centered RMSE in both years, no week-two or day-14 increase over 5%, no dependence on one launch for the full-period gain, and no sign reversal with half time step. A failure to beat the simpler local-gauge reconstruction limits any use to mechanism evidence. Do not select a geometry or change production from these previously seen windows.

## Calendar and protection

Standalone research alongside Sturgeon 2.1.3 (d4fb95ab) on public NOAA records. Use January 1 through December 28 of 2022 for fitting. For development use February through October 2023. Guard the 2024 targets until the stated transfer test is registered and locked. All dates in UTC. Do not access 2021, 2022-12-29 through 2023-01-31, November–December 2023, 2025 or later records. Leave the C97 extreme and calm tests, the Delta reserve and the private runner data alone.

A simulated issue limits observations by measurement time. Historical NOAA records provide no reliable first-receipt time here. Mark all reconstructed starts as such. Tidal predictions retrieved today are a published harmonic reference, without proof of issue vintage. The only eligible cycle-specific external forecasts are the forecast files from the matching NOAA SFBOFS cycle. Never substitute a later cycle, a nowcast, a nearby station, or data beyond the rival's reach. Date, position, depth, datum, units, missingness and file identities must remain auditable. No change to live parameters, production data, deployment or existing scores.

## Limits

The C100C geometry is a reduced research corridor. A held pair of river inflows cannot represent the full Delta or replace flood forecasts. The solver does not use observations from inland tide stations during the run.
