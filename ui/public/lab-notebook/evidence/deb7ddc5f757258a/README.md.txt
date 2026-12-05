# Restoring fresh radar observations

This experiment restores an observation delivery path. It changes neither
model currents nor their forecast skill. The fixed dates were already used
for development. `plan.json` records the earlier discovery probes; the full
production-path check was declared separately before that check ran.

The original CoastWatch `ucsdHfrW2` source returned an unknown-dataset error
and then timed out. Its NOAA upstream product remains available through the
[NDBC radar catalog](https://dods.ndbc.noaa.gov/thredds/catalog/hfradar.html).
The adapter now supports the explicit NDBC NetCDF subset provider, with one
configured ERDDAP fallback. Each provider has an independent cache; a successful
historical parity check does not authorize mixing their future revisions.

The parser checks named dimension order, coordinate/current/time units,
CF missing values and valid ranges, and applies packing exactly once. NCSS
normally sends decoded floats; raw OPeNDAP metadata describes packed integers.
The distinction matters: multiplying an already decoded current by 0.01 would
make it one hundred times too small. Available HDOP and contributing-site/radial
counts are retained. They are not an assertion of full QARTOD compliance, and
this change introduces no new score-selected quality threshold.

Freshness uses the newest time with a finite pair of current components,
not the last timestamp alone. The configured limit is six hours, with a
five-minute future-clock allowance. A successful but stale or empty response
fails over. If all sources fail, the failure and last successful provenance
remain visible and the cached data are not presented as a fresh comparison.
The source measures approximately the upper metre and remains distinct from
depth-averaged transported water; WCOFS may assimilate related radar data.

## Measured outcome

On December 3's fixed 24-hour overlap, both retained coast and Bay-offshore
grids matched every timestamp and finite mask exactly. Each frozen coordinate
had a unique match within the declared 1e-5-degree tolerance; the maximum
latitude/longitude differences were 3.815e-6 / 7.629e-6 degrees. The largest component difference
was **5.96e-8 m/s**, below the declared 1e-6 m/s decoding tolerance. The comparison
covered 26,702 coast and 9,719 Bay-offshore finite vectors. No tolerance, time
shift or mask was selected after seeing the result.

For the fixed December 5 02–19 UTC request, NDBC returned 17 hourly labels
through 18 UTC. The coast, offshore Bay and Central Bay contained respectively
16,747, 5,363 and 3,953 finite vectors, with the newest finite data about 1.83
hours old at acquisition. All three matching legacy controls timed out; these
failures are retained alongside the successful requests.

The actual `fetch_configured` path also passed three full **384-hour cold-cache**
requests. Each supplied 383 consecutive labels from the requested start through
18 UTC, explicitly reporting the one terminal hour not yet available. The
results were 380,405 / 150,683 / 92,676 finite vectors for coast / offshore Bay /
Central Bay. Cold requests took 51.48 / 40.80 / 35.61 seconds; incremental repeats
took 3.99 / 1.77 / 2.10 seconds and reproduced those arrays. These timings include
network conditions and are not a controlled performance benchmark.

Requests use at most 24-hour chunks, a 32 MB limit-plus-one-byte bounded read,
and, for NDBC's chunked acquisition, a 120-second acceptance budget checked around chunks. The
45-second socket timeout is **not a hard wall-clock cancellation deadline**:
the legacy controls took about 90 seconds each while trying network addresses.
No NDBC chunk finishing after that acceptance budget is accepted. The single-request
ERDDAP fallback has the socket timeout but no equivalent total-transfer acceptance
check. Research was
limited to one CPU, 3 GiB and zero swap; the reproduction used approximately
377 MiB peak. The production cache stores the complete requested history,
allowing explicitly reported terminal provider latency rather than replacing
a 16-day request with a short fresh window.

## Reproduction

`evidence/radar-raw-methods.tar.gz` contains raw HTTP responses, both source
snapshots, the final parser, fixed observation subsets, attempt receipts and
normalized full-cache field hashes. All 87 payload paths are hash-bound by
`evidence/manifest.json`; the archive is smaller than the notebook's 8 MB cap.
The original large caches remain hash-bound on compute.

```sh
python tools/validation/radar_provider_restore/reproduce.py \
  tools/validation/radar_provider_restore/evidence --work /tmp/radar-reproduction
```

This needs Python 3.12 or newer, NumPy and SciPy, an unused output directory, and no network or native
solver. It verifies the payload hashes, reproduces every fixed overlap/coverage
result, and replays all 51 captured production-path requests through the final
configured adapter. The six cold/warm phases reproduce all 36 normalized cache
fields exactly. The original failure receipts remain part of the public evidence.

The first local test invocation was blocked by Windows temporary-directory
permissions; rerunning with a new workspace temporary directory passed. No
science result was discarded because of that test-runner environment failure.
