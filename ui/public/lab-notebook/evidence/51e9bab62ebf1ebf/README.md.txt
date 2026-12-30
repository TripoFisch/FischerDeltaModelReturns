# Satellite water loss in the Delta

Registered on December 30, 2026 UTC. Read the [refresh plan](plan.md), [budget plan](poll-plan.md) and [coverage plan](edge-plan.md). The [replay](replay.py) and [receipts](receipts.json) distinguish stored observations from invented data used to exercise the feed.

## What failed

The 2.1.4 release check saw HTTP 404 for all six samples. The last shared week represented December 10–16 inclusive. The stored 4.0 mm total comes from that earlier week. The end of the interval is December 17 at 00:00 UTC. The [preceding audit](../bay_openet_20261228/README.md) found one series with December 17 and five ending on December 16. These records prompted the tests. The values below come from simulated services.

The [OpenET service schema](https://openet-api.org/openapi.json) still advertised the polygon route, daily interval and the required inputs on December 30. Its SHA-256 matched the [December 28 contract](../bay_openet_20261228/contract.json) exactly. No special meaning is documented for HTTP 404. [OpenET's API documentation](https://etdata.org/api/api-documentation/) requires an account. The isolated test machine had no configured credential. We did not move one, run a metered query or determine the active account quota.

The [provider quota page](https://openet.gitbook.io/docs/additional-resources/quota) lists tiers of 100 and 400 requests per month. One request per site on every hourly cycle would already need 4,464 in 31 days, excluding retries. The older control replay reproduced this number. The limits do not establish why the actual service responded with a 404. A [California data-access summary](https://etdata.org/wp-content/uploads/2025/12/CA-DWR-OpenET-Data-Access-Summary-September-2025.pdf) describes typical daily product availability within two to six days of an overpass. No universal delay can be assumed.

## Local decision

The regional collector reserves one batch of six polygon calls every two days in a file beside the store. This uses 96 requests at most across 31 days of normal, serialized cycles for this single region. A larger number of configured samples increases the spacing. A second process with a separate store, another application using the account or a lost reservation file changes this calculation. Do not count the same quota twice. Each slot replaces immediate HTTP retries. The tradeoff is up to two days between polls and longer delays if the service refuses a request.

The query ends yesterday in UTC and includes up to seven stored dates before the earliest missing date in the 60-day window. It inserts only missing observations. A zero is valid, a missing daily depth stays missing and an old value keeps its original measurement and retrieval time. No estimate is substituted. If the server rejects a request with 404 or returns an empty list, record that failure. Use an earlier end date on each of the next two scheduled slots, seven and fourteen days back from the last complete day respectively. Then start again at the last complete day. No other HTTP error triggers these probes. Older data do not count as a successful update.

For each area, report a weekly total only for seven completed UTC days with all six samples present and a final daily label at most 45 days old. Early registrations of this experiment distinguished the cutoff and the method from any estimate of source latency. The summary bounds observation dates, but a store of mutable observations does not reconstruct the exact data available to a historical forecast. OpenET remains a validation layer and the model never consumes these replays as forecast inputs.

## Test cases

| Scripted service | 2.1.4 or first trial | Selected local behavior |
| --- | --- | --- |
| No later dates, with an older response still available | Six errors under 2.1.4. One with one day of overlap. | Six replies with unchanged prior observations. Zero added dates. |
| One missing sample on December 25 | Five sites silently contributed to the week. | Use an earlier complete week until the sixth site returns. The recovered week uses all six. |
| Four-day delay rejecting any newer end, 49 hourly cycles | 294 failed calls | Six failed calls followed by six earlier-window replies. Common daily coverage advances from December 16 to 24. |
| Thirteen-day delay rejecting any newer end, 97 hourly cycles | All 18 requests failed under both earlier trials. | Twelve failed attempts and six accepted on the last slot. The common end advances to December 19 inclusive. An empty-list scenario gives the same result. |
| Complete service outage, 97 hourly cycles | 18 failures under both earlier trials | All 18 calls failed. Stored dates remain unchanged. |
| Four-day lag, returning all available dates, 744 hourly cycles | 4,464 calls with 4,278 rejected windows | 96 calls, same last date on January 25, 2027. Between updates the older control can be a day ahead. |

The first trial used a single day of overlap. The second used seven days. The selected trial also included the second older cutoff. Overlap increases the number of daily records requested by up to six compared with the first trial when there are no older holes. Filling a gap can require more of the 60-day window. This is a software and protocol check. The cause of the live outage remains unverified pending a comparison of authenticated responses.

## Reproduce

Use the repository root and an installed project test environment. Neither command needs a key or calls the provider. The test harness uses an isolated temporary store.

```sh
export PYTHONPATH="$PWD/python:$PYTHONPATH"
python tools/validation/openet_refresh_20261230/replay.py
python tools/validation/openet_refresh_20261230/replay.py --edge
python -m pytest -q -p no:cacheprovider python/tests/test_openet.py python/tests/test_openet_refresh.py python/tests/test_rain_melt.py python/tests/test_fetch.py python/tests/test_http.py python/tests/test_smap.py python/tests/test_virtual_fetch.py python/tests/test_river_operations_fetch.py tools/validation/bay_openet_20261228/test_feed.py
```

For the control use the same replay driver with the Python package and region in the 2.1.4 checkout. Its source revision is recorded in the receipts. The two intermediate implementations are stored in the receipts as unified diffs from the final files. Apply each variant in a separate disposable checkout, joining its line arrays with newlines and a final newline. The unaccelerated replay ran the unrelated area plans as well. It produced the same first-candidate report. All 81 focused regression checks passed. A district's true evaporation, forecast skill and service restoration require different evidence.
