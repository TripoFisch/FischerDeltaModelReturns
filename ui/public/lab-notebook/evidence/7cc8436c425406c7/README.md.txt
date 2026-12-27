# What actually reached the nine scheduled forecasts?

**All nine regions published using the expected model and regional
settings.** The three salinity fields passed their unit checks.
All 192 forecast inputs for the Golden Horn carried positive flow.
The habitat reports kept missing water separate from closed seasons.
These checks establish delivery. They cannot show whether water
forecasts became more accurate or fish were present.

The [plan](protocol.md) was registered before inspecting the scheduled
issues. We kept the first available qualifying publication seen for
each region on December 27, 2026 UTC. Six [snapshots](receipts.json)
taken from 11:35 through 12:43 preserve both earlier versions and
accepted receipts. Later checks read only the outstanding regions.
The release was `cbefe667bea525a1cdcd551303cfdfd1941287a6`. We
used the Sturgeon version of the Bay–Delta and ran no extra cycle.

## Water carried by the scheduled cycles

The [publisher](../../../python/fdmr_runner/publish.py) attaches
reaches with their own time stamps. The sample uses the tidal
reach clock. A later reach time cannot establish availability
at an earlier regional clock. Old and new values come from different
cycles. No pair here is a comparison with an observation.

| Estuary | Region UTC | Tidal UTC | Valid cells | Old maximum, PSU | New maximum, PSU |
| --- | --- | --- | ---: | ---: | ---: |
| Bosporus | 11:00 | 11:30 | 9/9 | 0.03180 | 17.600 |
| Humboldt | 11:45 | 11:45 | 11/11 | 0.06033 | 33.400 |
| Mississippi–Atchafalaya | 11:15 | 11:00 | 18/18 | 0.00186 | 1.650 |

The [previous salt files](../network_salt_units_20261227/issued.json)
and [river inventory](../network_weather_20261227/inventory.json)
are separate checks. Previously all 192 quarter hours at the head
of the Golden Horn were zero. The new issue recorded modeled
rainfall and runoff at that junction. Discharge ranged from 3.200
to 3.605 m³/s over the next 48 hours. We did not measure a response
to rain or change Venice in this test.

## What did the fishing reports contain?

Each count is one species on one publication date. All 18 open
entries without a habitat estimate carried a missing feeding score
and the unavailable state. All 21 closures stayed closed. None of
the 60 protected entries received a feeding score. The 45 positive
entries retained numeric scores. No open entry with an exact zero
habitat score appeared in these issues, so that case has only a
synthetic check.

| Region | Region UTC | Positive | Protected | Closed | Unavailable |
| --- | --- | ---: | ---: | ---: | ---: |
| Bay–Delta | 11:15 | 45 | 45 | 15 | 0 |
| Columbia | 11:00 | 0 | 3 | 6 | 3 |
| Puget Sound | 10:45 | 0 | 3 | 0 | 0 |
| New York Harbor | 11:15 | 0 | 3 | 0 | 3 |
| Rhine–Meuse | 11:15 | No report | — | — | — |
| Bosporus | 11:00 | 0 | 0 | 0 | 3 |
| Mississippi–Atchafalaya | 11:15 | 0 | 0 | 0 | 3 |
| Humboldt Bay | 11:45 | 0 | 3 | 0 | 3 |
| Venice Lagoon | 11:00 | 0 | 3 | 0 | 3 |

Counts matched the [earlier browser study](../field_release_20261227/chrome.json).
The new audit checks the published data files. **Retain the delivery
corrections.** The missing habitat inputs still need work. Holding and
competitor comparisons are N/A until we verify forecasts against
measurements.

## Reproduction

Run `python review_issues.py` offline from this directory to check
the archived summaries against [the decision](summary.json). The
[receipt tests](../../../python/tests/test_issued_receipts.py)
include missing and repeated snapshots. The original [collector](check_issued.py)
ran on the deployed runner with checkout and publish directories,
then the remaining region names. It reads the current publication
and file hashes. Repeating it today reads a different cycle. The
receipts contain aggregate field checks, not copies of entire forecasts.
