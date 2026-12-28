# Radar validation: fresh observations with explicit source history

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/radar-validation-restoration-20261205.html) · Bay and coastal interfaces · 2026-12-05 · completed

The new official NDBC acquisition path recovers fresh coastal and Bay radar observations. All three full 384-hour cold-cache requests and incremental refreshes pass; 383 consecutive hours are available with one terminal hour explicitly missing. Historical overlap agrees within 5.96e-8 m/s. This restores observation coverage, not model-current accuracy.

## Question

Can we restore fresh radar validation after the legacy delivery failures, while preserving units, quality information, source provenance and the full requested history?

## Method

Freeze the historical comparison and fresh acquisition windows before new outcomes. Retain the earlier discovery probes, the original cache hashes and all failed legacy requests. This is development evidence, not an independent model-skill test.

Add the official NDBC NetCDF subset provider and one explicitly configured ERDDAP fallback. Keep separate caches for provider, server and dataset identity. A successful overlap comparison does not authorize mixing future provider revisions.

Validate variable dimension order, coordinates, time and current units, CF masks and valid ranges, and apply scale and offset exactly once. Retain available HDOP, contributing-site and radial counts without fitting a new quality threshold to the scores.

Require the newest finite pair of current components to be no more than six hours old, allowing five minutes of future clock skew. Empty, stale, malformed or failed responses remain failures; retained historical data do not become a fresh observation simply because they are cached.

Compare December 3's fixed 24-hour overlap with two retained caches, then request December 5 02–19 UTC for coast, offshore Bay and central Bay. Subsequently declare and exercise the actual configured production path from empty caches for the full 384-hour request, followed by incremental refreshes.

Capture raw HTTP bytes, source snapshots and request receipts. Replay every captured configured request through the final adapter without network access, including after parser and provenance review changes. Root independently repeats that public reproduction from the published evidence package.

## Measured

Unique coordinate matches within the declared 1e-5-degree tolerance, exact timestamp support and paired finite masks, maximum component difference, finite vector counts, latest finite observation time and explicitly missing terminal hours.

Cold and warm acquisition duration, provider attempt history, bounded response size, preserved quality arrays and normalized cache-field hashes.

Failure behavior for stale, empty, malformed, oversized and missing data; separate provider caches; dimension, unit and CF-decoding regressions.

## Results

Both historical comparisons match every frozen timestamp and finite mask exactly, and every coordinate has a unique match within the declared 1e-5-degree tolerance: 26,702 coast vectors and 9,719 offshore Bay vectors. Maximum coordinate differences are 3.8147e-6 degrees latitude and 7.6294e-6 degrees longitude. Maximum current-component difference is 5.96046e-8 m/s, below the unchanged 1e-6 m/s decoding tolerance. No time shift, new mask or wider tolerance was selected after the result.

The fixed fresh request returns 17 hourly labels through December 5 18 UTC. Coast, offshore Bay and central Bay contain 16,747, 5,363 and 3,953 finite vectors respectively. The newest finite data are approximately 1.83 hours old at acquisition. All three corresponding legacy controls time out; their failure receipts remain available.

All three actual 384-hour cold-cache requests and their warm repeats pass. Each supplies 383 consecutive hourly labels from the requested start through 18 UTC, with the one unavailable terminal hour reported. Finite-vector counts are 380,405 for the coast, 150,683 for offshore Bay and 92,676 for central Bay.

Cold acquisition takes 51.48, 40.80 and 35.61 seconds respectively; incremental repeats take 3.99, 1.77 and 2.10 seconds. These are observed network timings, not a controlled speedup benchmark.

Public offline reproduction verifies 87 payload paths, both historical comparisons, all three fresh cases and all three retained legacy failures. It replays all 51 captured configured requests across six cold/warm phases and exactly reproduces all 36 normalized cache fields with the final adapter. The root reviewer repeats this successfully without network access or the original compute caches.

Thirty-five focused adapter and HTTP tests pass, together with the targeted Ruff checks. Research remains within one CPU equivalent, 3 GiB RAM and zero swap. The raw methods and observation archive is 4,716,662 bytes, below the notebook asset limit.

## Physics

Current units, packing, support and provenance are preserved across delivery methods, and stale or missing measurements remain explicit. Available quality metadata are retained. These checks restore usable observation ingestion; they do not certify every vector or change the physical model.

## Prediction

No improved current or forecast score is established by this experiment. The radar measures near-surface currents, which are a different observation operator from depth-averaged transport. WCOFS may assimilate related radar data, so agreement with this product is not automatically independent forecast validation.

## Decision

Select the NDBC primary path with an explicit fallback, independent caches and freshness checks for the release. Preserve failed-refresh visibility and raw source provenance. Use the recovered observations for the permanent matched contest against raw models, the corrected carrier and strong simple baselines; do not count restored coverage as forecast skill.

## Limitations

The fixed dates were exposed during development. No new ocean-current candidate or as-issued forecast is evaluated here.

The six-hour freshness criterion needs at least one finite paired vector at the latest valid time; it does not mean every map cell is fresh or observed. Coverage and quality metadata must remain visible.

Retained HDOP and site/radial counts are not a claim of full QARTOD compliance. This change introduces no outcome-selected quality threshold.

The 45-second socket timeout is not a hard total-transfer cancellation deadline. Legacy failures take approximately 90 seconds when network addresses are tried. NDBC's chunked acquisition has a 120-second acceptance budget checked around chunks; over-budget chunks are not accepted. The single-request ERDDAP fallback retains the socket-timeout behavior and has no equivalent total-transfer acceptance check.

Provider availability and delivery latency can change. The full-history checks permit the explicitly reported unavailable terminal hour; they do not replace a 16-day request with a short fresh window or silently merge another provider's history.

## Reproduction

Download manifest.json and radar-raw-methods.tar.gz into one evidence directory, preserving those filenames. The website serves Python source with a .txt suffix: save the linked reproduce.py.txt as reproduce.py. Using Python 3.12 or newer with NumPy and SciPy, run python reproduce.py EVIDENCE_DIRECTORY --work NEW_UNUSED_DIRECTORY. No network or native solver is required.

The archive preserves raw responses, both acquisition source snapshots, the final parser, normalized cache hashes, fixed observation subsets and failed-attempt receipts. The larger original caches remain hash-bound on compute; the public raw chunks reproduce their observations.

Check requested coverage, newest finite times and retained failures alongside vector counts. A successful HTTP response alone is not the acceptance criterion.

## Record history

- 2026-12-05 · Completed fixed-window parity and coverage tests, declared full configured cold/warm checks, and replayed public evidence through the final adapter. Root independently repeated the offline reproduction. Observation restoration is reported separately from forecast skill; deployment follows the required code and documentation audit.
- 2026-12-05 · Reviewed explicit physics, prediction and decision badges during the publication audit. Removed automatic keyword inference, which could mistake negated gains or retention of a control for candidate success. Original measurements, result prose and evidence are unchanged.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/radar-validation-restoration-20261205.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/radar-validation-restoration-20261205.json)
