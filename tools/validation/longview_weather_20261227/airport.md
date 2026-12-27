# Why did the weather term cool the river so much?

Registered December 27, 2026 UTC on c06ce12d3a7f62bdaaf8f634cac55d2d48cf6eeb.
The first [weather test](heating.md) reduced the predicted second-week
temperature in every month, even though calendar plus recent water
alone was already too cold in three of the four groups. Can we locate
the problem in the meteorological input?

## Verification only

Retain all twelve starts, the four local grid cells at Longview and
the exact issued 2 m air predictions. The tide gauge has no air sensor.
Use only routine reported air temperatures for Kelso Southwest Washington
Regional Airport, Washington (KLS, WBAN 24223), from the
[Iowa Environmental Mesonet](https://mesonet.agron.iastate.edu/request/download.phtml?network=WA_ASOS).
Confirm station and coordinates within 10 km of the water sensor.
Read the archived METAR time in UTC and convert Fahrenheit to Celsius.
Exclude missing, invalid, duplicate-time conflicts and special reports.
These air observations are verification targets only. No post-issue
observation may enter a forecast.

Compare at the actual METAR time to the GEFS weather point used in
the test, interpolating the issued values alone. Accept the closest
routine reading within 15 minutes of each forecast hour, earlier on
ties. Require a unique report and a target strictly after issue, no
later than 336 hours. Keep the original lead days by hourly slot.
Require at least 80% of clock hours per day in two starts per month.
Group days 1–3, 4–7 and 8–14. Include counts, bias, RMSE and signed
10th to 90th percentiles. Distinguish the daily historical air
reference from the actual measured anomaly. The airport and weather
grid differ in elevation and footprint. The archive may include later
corrections, with limited quality screening. No competing air product
or persistence test is used to judge water here.

## Decision

If GEFS minus local measured air averages at most −1 °C in the second
week for at least three supported months and is negative at all three
lead ranges in those months, test a correction learned from independent
earlier weather only. Otherwise hold that approach. Keep all results,
including counterexamples. No inference about fish, no adjustment to
the existing water scores and no production decision.
