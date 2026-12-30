# Can a long feed outage exhaust the runner while preserving the last usable ocean data?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/sea-retry-retention-20261230.html) · Whole-system quality assessment · 2026-12-30 · completed

A repeated bad current component used to add a file on every failed download. The updated retry retains the first rejected sample and keeps the unchanged forecast and its valid inputs available.

## Question

A rejected replacement may repeat before a new ocean field is published. How much storage does that consume, and can the retry avoid growth without risking the valid forecast or losing evidence for the rejection?

## Method

Use only synthetic files and a temporary ledger under the isolated test directory. Do not open, change or clean any actual feed cache. Inspect the current retry and publication ordering first. Force identical and varying rejected components repeatedly, inject a transport failure and then recover. Report counts and file sizes before and after. Verify timestamp, key, lead and public-product identity through failures.

Prefer not writing a replacement to durable storage before checking it. Compare safe approaches to keeping only bounded new forensic evidence during an outage while retaining the original and all accepted sibling components. Preserve the current refusal of stale, truncated or unusable sources. Do not hide exceptions or fabricate a new receipt. Never delete an existing user file to perform this study.

Only consider a local code correction if the original demonstrably grows, the corrected repeated retries have a bounded footprint, recovery succeeds, rejected input remains excluded and normal existing ocean tests pass. Preserve previous source evidence and require a rerun on the local corrected code.

## Measured

Rejected and accepted objects, total bytes and ledger entries across attempts, timestamps, recovery, immutable valid and original source checks.

## Results

With the same hourly range, six unusable current downloads plus one simulated transport interruption grew the test directory from 8 to 13 subsets. Bytes grew from 547,320 to 1,354,200. Alternating a missing column surface value and a fully missing field had the same growth.

The updated runs retained eight subsets and 547,320 bytes throughout. No existing source changed during the failure sequence. The previous published receipt remained identical. Recovery at simulated hour 17 fetched only currents, retained the hour 10 freshness of the other components and reached hour 48.

A separate simultaneous salinity and current outage retained the same set of files over seven failed attempts and required two replacement components. All 36 ocean tests passed. Repeated synthetic summaries were identical.

## Physics

Missing current or salt measurements at a wet node remain grounds to reject the entire candidate. Ordinary dry ground and measurements below the bottom follow the existing checks.

## Prediction

The last accepted window keeps its original timestamp and extent. This corrects recovery behavior without extending an unavailable forecast.

## Decision

Retain the local retry correction. Preserve prior evidence, commit the updated ledger before discarding a newly rejected duplicate, and leave normal post-success retention in place.

## Limitations

Only newly rejected downloads from the current invocation are retired. Prior failed samples, existing sources and accepted sibling components are preserved until normal pruning. The result bounds repeated rejection of the tested inputs. It does not cap accepted updates for different forecast windows, concurrent processes or interrupted writes.

No production data, network or real work directory was used. The mock file sizes are specific to this small grid.

## Reproduction

Include python/tests on the project Python search path and run python tools/validation/sea_retry_retention_20261230/outage.py. Keys beginning with None refer to the two repeated outage schedules. Compare them with after.json. Baseline before.json used the original implementation at the registered revision.

Run pytest on python/tests/test_sea*.py. Reproduction requires only the fake toolbox, synthetic data and a temporary directory.

## Record history

- 2026-12-30 · Recorded controls, acceptance criteria and exclusions before inspecting the new test results.
- 2026-12-30 · An early candidate stopped checking later hours of a partially missing source and failed the two-component regression. Restricted early skipping to missing datasets and repeated all tests successfully. Previously linked runner bytes are preserved.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/sea-retry-retention-20261230.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/sea-retry-retention-20261230.json)
