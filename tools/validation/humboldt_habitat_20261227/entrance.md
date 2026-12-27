# Does water at the entrance represent the northern slough?

Registered on December 27, 2026 UTC using revision
93d1287a1ea43464a6ada6508c29091f4e0bf1c7. See the [source plan](protocol.md)
for station and quality gates. That inventory inspected recent entrance
coverage and older slough observation availability only. This test
adds the contemporaneous entrance and weather records.

## Frozen question and controls

Can we provide temperature at Mad River Slough by carrying a thermometer
in from the entrance? If that fails, does exchanging water with the bay
and absorbing air temperature changes explain enough of the difference?
This is a retrospective spatial test at zero lead. It measures a physical
assumption under observed forcing and cannot demonstrate forecast skill.
No model promotion from this diagnostic.

Request [NOAA North Spit 9418767](https://tidesandcurrents.noaa.gov/stationhome.html?id=9418767)
water and air temperatures at UTC hours from March 2016 to September 2019.
Use the hourly product in metric units. If the entire month is missing,
use six-minute values only at exact hours. Require all flags clear. Use
approved [USGS Mad River Slough](https://waterdata.usgs.gov/monitoring-location/USGS-405219124085601)
temperature at matching UTC hours, no interpolation, rounding, rebasing or
site substitutions. No Hookton predictions given its uncertain map match.
Use only forcing at or before each target in the calculations. Neither
model may use observed slough temperature as an input. These are final
quality-controlled observations retrieved later. No assumption of timely
publication. No comparison to holding the latest observation or other
forecasts in a simultaneous reconstruction.

Test A carries the current entrance reading unmodified to the slough.
Test B is an uncalibrated, fully mixed heat budget. Exchange a box with
entrance water on a one-day time constant and relax it to the local
air thermometer on a two-day time constant. This is a sensitivity test
of a shallow residence and weaker air coupling. They are hypotheses,
not estimates of residence or a complete surface heat flux model.
Update exactly for one hour at constant forcing with the weighted
equilibrium (two parts water to one part air). Start at the incoming
water temperature, discard 72 hours after initialization or a gap of
over six hours in either series. Carry only the previous known forcing
when missing for at most six hours. For paired comparison require
unfilled current observations for water and air. Keep separate counts
and results for A on all valid water pairs. No fitting, alternative
time scales, date selection or retries on the same period.

## Checks

Use every full month from April 2016 through August 2019. Report April
2016 through December 2017 separately from January 2018 through August
2019. Within each, distinguish May–August (migration months in the
[halibut rule](../../../regions/humboldt-bay/fishing.toml)) and all other
months. In each of four groups require at least 70% of all clock hours
for both methods. Show monthly coverage even in sparse months. Report
absolute error, bias (estimate minus observation), 90th percentile of
absolute error, fraction of wrong halibut temperature categories (below
10, 10 to below 18, 18 and up), missed hours and false alarms at or
above 18 °C. Also give hours below 8 and above 22 °C as context for the
protected species screen. These are water measurements only, with no
species presence, behavior, catch or fishing recommendation implied.

For a later temperature field trial require mean absolute error at most
1 °C, 90th percentile at most 2 °C, at least 90% correct halibut bands
and recognition of at least 75% of hours at or above 18 °C where there
are 24 or more such hours, in every group. Require B to lower paired
mean absolute error by at least 5% without raising paired 90th percentile
or total category error in any group. Otherwise withhold the candidate.
Preserve source receipts. Record negative and insufficient outcomes.
