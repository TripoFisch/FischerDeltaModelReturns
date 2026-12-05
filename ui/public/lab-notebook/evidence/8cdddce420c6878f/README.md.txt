# Matched contest: short prospective evidence and frozen competitors

The December 4, 2026 snapshot scores all three published regions on the new
compute server. It contains **no verified 14-day forecast result**: the longest
elapsed prospective lead is 17.47 hours in Bay–Delta, 12.37 in Rhine–Meuse and
13.39 in Columbia. Older rows without successful publication receipts remain
separate. This is an initial contest scorecard, not a completed assessment of
long-range skill or a claim of superiority over other operational models.

## Observed strengths and weaknesses

The table uses code fingerprint `45209223a033`, default live predictions,
matched rows within each comparison, and a micro-average across the available
stations and lead bands. Repeated station/issue pairs are not independent
events. The full retained station breakdown and model/region/calibration
fingerprints are in [results.json](results.json). Units must not be mixed.

| Region / quantity | Pairs | Model RMSE | Raw source RMSE | Persistence RMSE |
|---|---:|---:|---:|---:|
| Bay temperature, °C | 194 | **0.354** | 0.925 | 0.432 |
| Sacramento river temperature, °C | 48 | **0.173** | 0.267 | 0.239 |
| Bay salinity, PSU | 16 | 2.062 | 7.361 | **1.657** |
| Delta flow, m³/s | 80 | **14.618** | unavailable | 68.791 |
| Delta EC, µS/cm | 382 | 1161.200 | unavailable | **234.056** |
| Delta salinity, PSU | 32 | 2.737 | unavailable | **0.229** |
| Sacramento river flow, m³/s | 70 | 15.826 | unavailable | **6.635** |
| Coast temperature, °C | 18 | 2.475 | unavailable | **0.127** |
| Maas flow, m³/s | 42 | **76.367** | unavailable | 101.064 |
| Nederrijn flow, m³/s | 42 | 5.717 | unavailable | **4.809** |

The harmonic-plus-recent-residual competitor gives Delta EC RMSE 203.313 µS/cm
on the same 382 pairs and Delta salinity 0.303 PSU on 32 pairs. This is a serious
initial-state/transport target, even though the sample is short. Bay salinity
improves its raw source substantially but still loses to simple competitors.
Columbia's sparse station groups are retained; a regional skill ranking from
them would be premature. Exact-issue default/own-solver comparisons are also
retained, rather than treating different issue schedules as a fair contest.

**All simple baselines in this frozen historical snapshot are reconstructed
from revised history.** They are useful diagnostics but their original
availability is not certified. The new runner freezes their actual inputs and
coefficients at forecast capture, so subsequent revisions cannot improve or
worsen the issued competitor. Newly captured and legacy competitors never
share a score group. Unsupported/malformed snapshots do not silently fall back
to revised history. Source-model values were already archived with each issue;
held tails beyond their native support remain excluded.

## Radar reliability

The actual published Bay–Delta cycle `20261204T1515Z` recovered its coastal
radar comparison before this code change. It reports 177,779 matched pairs,
652 cells and 334 hours of valid-time overlap, **not 334 hours of forecast lead**:
vector RMSE 0.226 m/s, demeaned 0.189 m/s, with complex
correlations 0.314 and0.419. This is real published recovery, not merely an HTTP
probe. The raw top-level field gives 0.239 m/s; the carried depth-average and
surface radar do not have identical vertical support, so these numbers do not
establish a same-layer correction win.

The adapter now preserves a bounded provider error body, exact public request,
payload hash and returned time window; a sidecar distinguishes failed refresh
from last success. A failure preserves cache bytes and fails the current check.
Changed coordinates or source servers cannot be combined as one cache. This
does not claim to fix NOAA's intermittent service failure or retry 404 blindly.
Shared retries remain unchanged; terminal transient HTTP failures wrapped by
the shared client retain a message, rather than a structured provider body.
The [NOAA dataset](https://coastwatch.pfeg.noaa.gov/erddap/info/ucsdHfrW2/index.html)
describes hourly surface currents; that observation depth matters to validation.

## Reproduction and retention

`snapshot.py` made read-only SQLite backups of the three ledgers and only their
needed observation series, capped at five million rows. The snapshot contains
412,346 observations, through cutoff 1796402857. Measurement and fetch times
cannot exceed capture; overwritten observation versions are not reconstructed.
Input hashes are in [input-manifest.json](input-manifest.json).

The capped compute run used 6.108 CPU seconds and 343.4 MB peak memory. Full
reports, frozen source and inputs remain at
`/srv/fdmr-compute/contest-20261204/{inputs,source,results}`; no long scoring
transaction was run on the live store. [receipt.json](receipt.json) records the
executed source hashes. Run the contest CLI with the explicit frozen cutoff,
then `python tools/validation/matched_contest/summarize.py REPORT_DIRECTORY
OUTPUT.json`. `results.json` preserves all prospective station groups and
comparison masks while omitting bulky historical groups; full-report hashes
bind it to the retained originals.

Next gates: accumulate genuinely issued multi-event day 1–14 samples, score
coherent ensemble CRPS/coverage/reliability, and beat strong baselines at the
stations and leads that matter. A healthy archive alone does not pass them.
