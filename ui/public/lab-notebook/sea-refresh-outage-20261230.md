# What happens when an ocean outage lasts beyond the next refresh?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/sea-refresh-outage-20261230.html) · Whole-system quality assessment · 2026-12-30 · completed

A long outage kept accumulating otherwise valid ocean files. Checking the suspected component first reduced storage in some cases, but skipping healthy downloads delayed recovery by up to 12 hours when another service failed.

## Question

The first retry study bounded rejected files. Can a prolonged outage still waste disk space when otherwise valid components expire before the failing provider recovers?

## Method

Use only the synthetic test toolbox and temporary files. Start with an accepted publication, then introduce the same bad component across three scheduled refresh deadlines including the change of day. Keep the former publication and all historical source bytes unchanged while the outage continues. Inject an unavailable service as a second failure type. Check that a clean retry has the entire common forecast window without altered issue times.

If valid sibling files accumulate, test prioritizing a known failing component before renewing stale siblings. Test a second approach of validating a single known retry independently of any stale field. Do not use stale values to publish, alter the original issue time or discard existing usable histories. Report all downsides including extra requests, potential starvation of healthy components and treatment of unrelated failures.

Only consider a candidate after successful first run, unaffected ordinary refresh, late forecast extension, repeated provider failures and exact-hour recovery, with no fabricated values. Leave the production path unchanged if real coverage could be lost. No inspection of real caches.

## Measured

Number and size of files and entries, fetch order, count of accepted responses, public identity, freshness and lead times.

## Results

After the first publication, 40 hours of unusable northward speed or service loss grew the original cache from four dynamic files to 17, with just one rejected file. Independent screening held eight files and required 47 subset calls instead of 56. Reordering alone did not help with invalid values.

When the advertised forecast extended during the salinity outage, retained files peaked at 26 for the control and eight for the independent screen. All three recovered at hour 40 with coverage through hour 96. The oldest selected check time was hour 31 for the original and hour 40 for the independent screen.

Without a prior rejected component marker, plain service loss retained 16 files under all three policies. With one day of history the independent screen needed more storage after ordinary pruning, even though it used less during the outage.

The independent screen delayed recovery from hour 25 to 37 when sea level became unavailable after salinity recovered. It took 37 dynamic requests instead of 22, leaving 59 hours of forecast instead of 71. A one-request budget delayed recovery by one hour in its separate case.

A separate follow-up changed the initial salinity fault to service loss after the first bad sample. Both priority and independent screening then delayed recovery by 12 hours. The primary 736 attempts and the 75 additional attempts are reported separately.

All prior published products and earlier input files remained unchanged during failed retries. The recovered flow and quality files covered the entire common window with the original check times. The ordinary path was identical across methods.

## Physics

This checks the continuity and timing of the inputs. Synthetic current, level, temperature, salinity and total depth values were verified on the wet mesh against their generating functions, with the published field format's quantization allowance.

## Prediction

This comparison measured service recovery, retained files and available forecast hours only. It provides no estimate of marine forecast accuracy.

## Decision

Reject both alternatives for use in the operating path. Either can defer a useful forecast by skipping a component that is still healthy. The synthetic harness is separate from the runner.

## Limitations

The examples are deterministic service simulations. Local availability, parallel workers and real provider receipt clocks are not estimated by them.

The service catalogue remains reachable. The byte counts cover retained synthetic dynamic subsets, excluding staging, metadata and publication storage. A valid field clock does not establish a new ocean simulation issue.

## Reproduction

Follow the offline instructions in the linked guide using the registered revision and matched native environment. Run the synthetic matrix and separate guard in a new temporary directory. Compare all three receipts exactly, then run the 14 focused checks.

## Record history

- 2026-12-30 · Recorded controls, acceptance criteria and exclusions before inspecting the new test results.
- 2026-12-30 · Fixed the exact synthetic schedule, unrelated-failure and budget controls before evaluation at 19:35 UTC.
- 2026-12-30 · At 19:39 UTC, before comparing outages, the first valid fixture failed a provisional direct float check by up to 0.000006614 m. Inspection of the FDF encoding confirmed half-bin rounding over 65,534 intervals. Test analytical values against that documented error plus float32 roundoff. Keep all hourly coverage, source and recovery checks unchanged.
- 2026-12-30 · The primary matrix showed that skipping valid sibling downloads can defer recovery. Before the additional implementation guard at 19:41 UTC, retain every policy and scheduled different-failure control, changing only hours 11 to 24 to salinity transport loss following the same bad first salinity sample at hour 10. Measure recovery time, attempts and minimum receipt times to determine whether the priority rule also starves an unrelated component. Keep this follow-up distinct from the primary comparison.
- 2026-12-30 · Closed at 19:44 UTC. Both alternatives lost coverage in controlled second-failure cases. No operational or deployment change.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/sea-refresh-outage-20261230.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/sea-refresh-outage-20261230.json)
