# Can a weather-driven forecast replace held river flow?

Registered 27 December 2026 UTC against 5d1ece07f7f177b3ca485f0a8d2efd9f9adec423.
The published Columbia reach currently extends measured Willamette flow by
holding it steady. The first check is whether [NWRFC](https://www.nwrfc.noaa.gov/rfc/)
actually supplies the discharge needed to test another input.

## Scope and controls

* Match Salem and Newberg to the exact USGS numbers 14191000 and
  14197900. Inventory all four tributary gauges in the same reach. Inspect
  Bonneville separately. There the boundary is outflow from a regulated dam.
  Inflow does not qualify. Exclude substitute sites, unverified units, stage,
  missing or stale issues, and any extrapolation in the source series.
* Inspect official identifiers, issue stamps, forecast times, units and
  availability of archives. Save the original bytes apart from the public
  report and record their URL, time of retrieval and SHA-256. Use only
  public sources. End the source survey after the first usable official
  endpoint and a search for issued archives or the end of this work session.
* Exercise the existing river forecast interface in isolation on verified
  sources. At a simulated issue time, require an eligible forecast actually
  captured by that time. Reject future, stale (over 24 hours old) or mixed
  issues, duplicates, nonfinite or negative flows, unsupported units and
  malformed clocks. Prove no future readings are consumed. No valid input
  must leave the current fallback intact. Require both normal and fault tests.
  Report real start and end times, gaps and reach by site.

## Limits

This is a source and integration check. Zero forecast errors will be scored
here. Reserve all measured outcomes after the source issue and register a
separate comparison before scoring. No lookahead through an updated feed.
A pass authorizes an isolated forecast comparison only. No settings change,
no claimed accuracy advantage and no public forecast made in this study.
Only an exact match of measurement, place, issue and lead will count for
a head-to-head test. Keep holding the last reading as a separate control.
