# Could a single water reading describe species habitat around Venice?

27 December 2026 UTC, `22d54cfc9ffc6381be1101120cd405f5f053aca3` after the [file inventory](protocol.md).
Freeze the 2018–25 ARPAV lagoon probe CSVs. They share consistent column
positions and units, unlike earlier schemas. Exclude 2026, all fish
outcomes and other water bodies. Test observed differences only. No
forecast, causal, fishing or live model claims.

Read station, Gauss–Boaga west coordinates, local sampling date and
clock, depth in metres, water temperature in °C and practical salinity
in PSU from the same row. Require a station label, positive coordinates,
Venice lagoon, a date in the file year and a valid clock. Accept only
finite numeric pairs in −2 to 40 °C and 0 to 50 PSU. Reject text flags,
empty fields and unknown times. No interpolation or translation into
UTC. Use signed depth as recorded. For the shallow comparison require
absolute depth at most 0.50 m. Report the depth sign and flag any
ambiguity. Do not pool bottom samples, assume a thermometer datum or
synthesize an hourly series. Identify sites by station code. Report
coordinate shifts over 100 m and omit those sites. Reject exact repeats
of time and depth with conflicting values. If more than one shallow
value is available per site and date choose the one closest to 0.25 m
in absolute depth, then earliest time. Count days, quarters, accepted
rows and exclusions. Save aggregate results and source receipts.

Require at least five common stations, each with at least four dates
in three calendar quarters in each of at least two common years.
If that fails, report the support gap and stop. Otherwise pair the
selected readings from different stable stations on the same date
within 60 minutes and 0.10 m of the same signed depth. Use the existing
[seabass and seabream factors](../../../regions/venice-lagoon/fishing.toml)
with migration selected by the observed month. Compare temperature
and salinity separately, then their product. Compare 2018–21 and
2022–25 separately. For each period require 100 pairs over 20 survey
dates from at least five stations. Require root mean squared difference
at most 0.5 °C and 1 PSU, and at most 5% unequal combined ratings for
a common value to be plausible. Show median and 90th percentile
absolute differences, wrong factors, number of dates, and a second
check with equal weight per survey date. Do not treat repeated points
as independent. A pass could only prompt a more local study. Do not
fill the public field.
