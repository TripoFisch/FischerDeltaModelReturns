# Can the Delta's water temperatures be checked with real forecast inputs?

Registered 27 December 2026 UTC at 655be17056a5ff3effa822545798df178f2385a2.
The [first inventory](../field_outlook_20261227/README.md) found no
channel temperature in the Sturgeon Delta publication. This checks
whether the original weather and thermometer data could support a test.
Use the [existing station list](../../../regions/sf-bay-delta/dsm2.toml)
only for the observation and driver definitions. Use no DSM2 forecasts.

## Freeze and scope

Take a single read-only snapshot of the runner store with a query cutoff
of 08:00 UTC on 27 December. Preserve only versions in the store with
write time at or before that cutoff. Also count newer versions to show
missing history. A new operational candidate requires a new protocol and
a later issue cutoff. Do not look at subsequent measurements. Exclude
Martinez from the study entirely, preserving the active confirmation.
Other inputs are the five river water thermometers, Sacramento,
Stockton and Travis airport weather, Rush Ranch weather and the central
Delta NWS forecast grid cell. Include the six configured check sites
Mallard Island, Rio Vista, Beldon Landing, Holland Cut, Old River at
Highway 4 and Turner Cut. No substitutes.

Consider nominal starts at 08:00 UTC each day from November 27 to
December 27 inclusive. For an observed water temperature input require
degrees C, at least 20 occupied hourly bins in the 25 hours up to the
start, and a most recent value no older than two hours. Count only
finite measurements from the past also written by the start. Show the
difference when ignoring write time as a diagnostic of lost history.
Summarize coverage for weather observations over the preceding 30 days.
Count the common forecast hours for air temperature, dew point, cloud
and wind speed in the following 14 days. Require correct units, a single
parseable NWS issue at or before the start and receipt by the start.
Distinguish contiguous forecasts from any gaps. Do not extend missing
weather through repetition or use later weather as input.

## Decision

A historical comparison needs at least five starts separated by a day,
each with 14 days elapsed by the cutoff, at least four simultaneous
eligible study gauges and 120 contiguous forecast hours at the start.
A smaller sample supports only a feasibility check. For the most recent
start show the same coverage against the same requirements except maturity.
If the mutable store has lost versions, report the limitation and propose
independent capture. A gap here says nothing about the provider's archive.
Do not score actual temperatures, fish or competitors in this inventory.
Keep unavailable series and adverse results. Preserve observation
snapshots and prediction digests separately in any later forecast study.
No operational or scorecard changes.
