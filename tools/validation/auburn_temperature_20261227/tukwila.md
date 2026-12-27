# Which archived weather forecasts can we match to the tidal Duwamish?

Registered December 27 UTC on `54dbb2bdb3759c959bc4f57ace7514b3f1c16b03`.
The [alternate screen](alternate.md) found USGS 12113390, 35 m from
the upper tidal Duwamish line. The site is at Tukwila, separate from
Auburn and Tacoma. More than 96% of clock hours in each of four
sample months had readings. That does not mean earlier versions were
available when the forecasts would have started. Verify actual source
versions before deciding whether to run any water forecast.

## Frozen sources and time tests

Take 48 quarters of USGS 12113390 from January 1, 2015 to December
25, 2026 inclusive. Apply exactly the same sensor identity, times,
units, flags, uniqueness, gaps and checksums as the earlier screen.
Require the four overlapping monthly extracts to agree, reporting
any revisions. No other water measurements. No interpolation. Keep
only exact UTC hours. For the weather sample use the same [25 earlier
NOAA global forecasts](../morgan_heat_20261227/weather.md) for their
original starts, without substituting a later run. Count support
before extracting any temperature for Tukwila. Check NOAA's SSCOFS
station inventory for an actual temperature match within 500 m in
the same water, with compatible depth, on August 1 and December 1
at 03 UTC. Record N/A if unsupported. Do not compare the river to
an ocean or bay forecast at a different location.

Apply the [previous coverage rule](protocol.md) to all 35 potential
2026 starts. A full year requires 24 starts and four per quarter.
Use source modification timestamps rounded up to whole seconds.
Use only training data versions dated by January 1, 2026 UTC.
Exclude every input hour having a modification after the relevant
forecast cutoff. Require the last reading to be within two hours
of the assumed two-hour and six-hour reporting delays, with 58 of 72
valid hours at each delay. Report availability of a measurement
at the same hour a day earlier. Every complete target date must
contain at least 20 exact hourly observations. Report any shortfall
in on-time versions separately from missing measurements.

## Interpretation

For a separate fixed transfer of the recent-weather method require all
seven training years from 2015–21 at 80% or better and at least 18
of the 25 shared weather starts, with four or more each in the second,
third and fourth quarters. Do not use replacement hours, a different
gauge or another reporting delay. Report metadata limitations and
alternatives requiring separate registration. No model errors or
decisions about biological performance in this screen. Stop at
coverage if either test falls short.
