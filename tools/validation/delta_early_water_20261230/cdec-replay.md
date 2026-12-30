# When an empty CDEC page is suspicious

Recorded 30 December 2026 UTC. The primary [water inventory](README.md) found 53 cases in 94 repeated public requests in which a valid empty JSON array became a populated array minutes later. These include group requests and controls. They are correlated, and they do not estimate an outage rate. A row containing only a missing marker is not a recovered measurement.

## Local change

Normal network retries in [the common client](../../../python/fdmr_adapters/http.py) cover transport failures and selected status codes. A correctly encoded empty array is successful by those rules. The [CDEC adapter](../../../python/fdmr_adapters/cdec.py) can now check one such response when both prior evidence and a gap are present. It shares the same logic between single and batch fetches. The common client is unchanged.

- Both latest stored observations in the requested chunk must have values. Their source, station, parameter and unit must match the request. They must be consecutive at the expected interval and on the correct PST reporting clock. The store does not record the duration. This is a conservative inference. Irregular events, time shifts, an unknown station and a request without overlap all skip the retry.
- The existing data must also leave at least one expected time unoccupied. No retry for null, a nonempty partial batch, or a page containing only missing markers. The optional call preserves all stored non-null values it sees. Ordinary nonempty agency updates retain the usual revision handling.
- One reservation per process per 120 seconds, and at most one per fetch call even across many chunks. The adapter waits five seconds without holding the lock, then makes one additional call to the original URL. The default HTTP client uses a socket timeout of at most 15 seconds and zero network-level retries for that call. This is not a total transfer deadline. Independent processes and injected custom clients have their own limits.

## Archive replay

The [offline script](adapter_replay.py) uses the same empty and later responses to the June 15 to June 17 short requests. The store begins with two observations taken from the corresponding screened later reply. Each test is treated as a separate polling cycle. The later replies were obtained minutes apart, so a live service may remain empty after the five-second wait. This simulation tests recovery conditional on availability. It does not prove a live result.

| Site | Already cached | Extra valid observations | Extra calls after final check |
| --- | ---: | ---: | ---: |
| Martinez | 2 | 187 | 1 |
| Lisbon | 2 | 186 | 1 |
| New Hogan | 2 | 46 | 1 |
| Harvey O. Banks | 2 | 0 | 0 |
| Delta Cross Channel | 0 | 0 | Ineligible |

The first candidate spent a request even though both available daily pump observations were already present. The final candidate skips fully populated intervals. The short Delta Cross Channel response contained 49 missing markers and could not seed the fixture. The wider June archive has a different retrieval time and does contain measurements. Neither response was edited. The script compares the final screened observations including their values and qualifiers, not just counts.

## Running the checks

From the root of the repository with the project Python environment set up, use the following.

```sh
PYTHONPATH=python python -m pytest -q python/tests/test_cdec*.py python/tests/test_fetch.py python/tests/test_http.py python/tests/test_store.py python/tests/test_river_operations_fetch.py python/tests/test_virtual_fetch.py
PYTHONPATH=python python tools/validation/delta_early_water_20261230/adapter_replay.py "$ARCHIVE" "$OUTPUT"
```

The first command uses fixtures. The second requires the frozen public files identified by [the manifest](receipts.json). Compare against [the final replay](after.json). For the [control](before.json), the adapter was unchanged from commit `9ce238e76a72a33107997b69def01599e02faee5`. The [intermediate result](before-coverage-guard.json) is preserved as a diagnostic. The current code and checks remain local.
