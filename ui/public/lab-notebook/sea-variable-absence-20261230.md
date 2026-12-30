# Will a complete clock with a missing ocean variable recover?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/sea-variable-absence-20261230.html) · Whole-system quality assessment · 2026-12-30 · completed

An ocean subset could have a complete time axis and no usable variable at all. Every tested missing dataset used to block recovery. All ten cases now request just the missing component.

## Question

Some invalid ocean inputs include every time but omit a current, level, temperature or salinity dataset. Does the next run fetch the necessary component without losing accepted input history?

## Method

Use only small synthetic archives in temporary guest directories. Remove one required data variable at a time, both before first ingestion and inside a synthetic previously fetched component. Include both currents separately. Check that an absent variable is treated as unusable even when timestamps are complete. Preserve the actual reference snapshot, unexpired inputs, requested lead and age.

For new input prefer explicit dataset presence validation at ingestion before registration. For simulated existing files, route a missing expected key into an isolated retry without widening the error boundary over unrelated programming exceptions. Include negative controls for nonmissing data, clock gaps and the normal unavailable network case. Do not access a live service or any real caches.

Repeat independently and run the ordinary ocean tests. Only retain a code correction if all missing variables recover and the assembled field, age and component selection match an uncorrupted run. Report which exceptions remain outside this test.

## Measured

File, time, component, ledger eligibility and successful complete recovery, including reference identity.

## Results

For each of the two current directions, salinity, water temperature and sea level we tested an absent dataset during download and in a previously stored synthetic subset. All ten originals raised KeyError, with no scheduled repair. All ten failed again on the next attempt.

New downloads now verify required keys while reading their clocks. Previously stored subsets with an absent key are marked unavailable when read. Both cases left the earlier publication intact and restored the full 48-hour endpoint with one replacement download.

Freshness remained at simulated hour 10 for a new subset and hour 9 for a previously stored one. Successful retries did not assign a new clock to older inputs. The ten cases and all supporting ocean tests passed, 36 in total.

## Physics

A timestamp alone cannot provide an absent component of a current vector. The loader checks required datasets without loading every large array twice.

## Prediction

This prevents an unusable file being silently considered current. It does not change the ocean model or measure new forecast skill.

## Decision

Retain the key check and targeted component retry. Do not suppress unrelated exceptions. Existing coordinate, shape, time and mesh validation still applies.

## Limitations

These files are synthetic. They do not quantify the incidence of archive damage, and no program can supply data a provider has not reported.

## Reproduction

From the project environment with python/tests on the search path, run python tools/validation/sea_retry_retention_20261230/outage.py. Compare the five variable names with before.json at the registered revision and after.json on the corrected branch. False means new input, true means previously stored.

Run pytest on python/tests/test_sea*.py using only synthetic files.

## Record history

- 2026-12-30 · Recorded controls, acceptance criteria and exclusions before inspecting the new test results.
- 2026-12-30 · Replayed each component for both ingestion paths. The baseline publication was unchanged throughout the outages. No service or real archive was accessed.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/sea-variable-absence-20261230.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/sea-variable-absence-20261230.json)
