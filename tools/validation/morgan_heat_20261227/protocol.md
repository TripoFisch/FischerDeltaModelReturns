# What did we know about lower Atchafalaya temperatures before a forecast?

27 December 2026 UTC at `280a3d8a70ca86bfc3253cc2f10c9665e46719f2`. The [gauge screen](../red_drum_20261227/README.md)
located USGS 07381600 on the lower Atchafalaya at Morgan City.
Temperature was well sampled in two January and July windows and
early December. Those coverage counts have been seen. They cannot
tell us which values would have been available for an earlier forecast.
No Sturgeon temperature is issued on this network. Do not alter the
published water or fishing model. This first experiment checks data
and agency coverage without fitting or comparing errors.

## Source and timing

Acquire USGS instantaneous water temperature 00010, statistic 00011
in °C. Use 2015–2025 for history and January 1–December 25, 2026
for possible trials. Require the surveyed station, time-series ID,
units, positions and approved or provisional readings, no qualifiers,
chronological unique exact UTC hours, no interpolation or imputation.
Count removed readings, off-hour measurements and gaps. Preserve
source receipts including SHA-256 and exact query dates. Check finite
temperatures in −2 to 40 °C. Stop for inconsistent series, units or
pagination. Do not open any fish records or protected forecast trials.

Use 00 UTC on the first, eighth and fifteenth of January–November
2026 plus December 1 and 8. For lead days 1 through 14 require at least
20 exact hourly measurements in each following full UTC day. For inputs
require the source modification time, rounded up to the next second,
at or before the forecast start. Retain this constraint even for
previous-year training data. Later versions can verify water only.
Use reporting delays of two and six hours independently. Require
58 of the previous 72 hourly readings at cutoff and the latest no
more than two hours old at that cutoff. Count actual support by
month and lead. Report revisions separately from measurement gaps.

For a full-year test require 24 complete starts and at least four
starts in each calendar quarter passing both delays. Require six
prior years with at least 80% usable hours each by the beginning of
the trial. If these criteria fail, report the gaps and reserve any
different lead, date selection or source for another investigation.
Do not use later replacements to fill gaps.

## Other products

Look for NOAA water temperature forecasts at this station or on the
same channel within 1 km with a verified water connection, matching
depth support and archived issue times. A tide, discharge, salinity
or weather forecast alone is insufficient. Check the relevant
operational ocean product's station list and river prediction site
information. Record any verified reach and sampling times, or explain
what prevents a matched test. No points for unmatched hours. No
claim about angler success or site suitability. Any forecast trial
needs a separate registration, with holding scored independently.
