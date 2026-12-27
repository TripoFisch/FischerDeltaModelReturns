# Can Green and Passaic forecasts use the coming river flow?

Registered 27 December 2026 UTC on d7311609dd183e500ced58816b25f62d5afa3014.
The [issued forecast review](../field_outlook_20261227/README.md) found
held upstream river flow on two Green and four Passaic starts with
suitable controls. This first study checks sources and dates only.
Do not score new forecast errors, select travel times or tune a model.

## Scope

Use the upstream and main gauges from the [Puget Sound](../../../regions/puget-sound/region.toml)
and [New York Harbor](../../../regions/ny-harbor/region.toml) configurations.
In Washington, check the Green at Palmer (12106700) and Auburn (12113000).
In New Jersey, check the Passaic at Chatham (01379500), Pine Brook
(01381900) and Little Falls (01389500). Check NOAA NWPS original
identities and stage and flow forecasts, and contemporaneous archived
forecast series from [Iowa State](https://mesonet.agron.iastate.edu/request/hml.php).
Include operator release forecasts if they can be tied to the correct
location and release time. Do not turn a reservoir inflow into an
outflow, or substitute downstream observations for scheduled releases.
Keep the present issue separate from the 2026 historical coverage.
Capture retrieval times and checksums. Distinguish provisional histories
from actual forecasts, flood thresholds, outlooks and hindcasts.

## Decisions

Check at each start in the [existing audit](../field_outlook_20261227/trials.json)
whether a single archived discharge forecast for that gauge is eligible,
first 1 to 24 hours old and again 6 to 24 hours before Sturgeon's recorded
input origin. Use only unambiguous issue times, sites and units with
finite physically possible values for the original forecast targets.
Choose the newest age-eligible issue without switching to an older one to fill missing values. Record native cadence, support and first and last targets. Count distinct
issues and missing metadata, service errors and unmapped sites.
Show gaps and never extend a comparison beyond a source's verified end.
Retrospective issue times alone cannot establish when inputs arrived.
Document any source delivery evidence. Preserve current forecasts
separately, including any failures.

A candidate input needs a matching upstream site with at least 48 hours
of uninterrupted future flow at both age rules on at least two dates.
Availability warrants a new test only. A competitor check requires the
same downstream gauge, quantity, compatible issue, measurement times
and lead horizon. Stage alone cannot substitute for discharge. Give no
credit for availability or for missing competitors. Report unverified
coverage plainly. Never use a downstream competitor's forecast as its
own upstream predictor. No change to the live model, score or release.
