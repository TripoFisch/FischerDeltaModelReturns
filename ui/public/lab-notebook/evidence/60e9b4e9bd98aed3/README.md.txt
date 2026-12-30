# Why an ocean outage can still fill storage

An ocean forecast needs current, salinity, temperature and level over the same hours. When one feed fails, the other three can still supply useful files. The [short outage experiment](../sea_retry_retention_20261230/outage.py) limited rejected samples. This experiment found that **repeatedly renewing the other three components also uses storage**. Skipping those healthy downloads can cost a usable forecast.

## Decision

Reject both proposed changes. In a sequence of two independent disruptions the existing runner recovered at hour 25. A policy that checked a replacement in isolation recovered at hour 37. It had skipped the last good level file while salinity was unavailable. The simpler priority policy also lost 12 hours in the separate service-loss guard. No candidate reached the operating code.

## What happened over 40 hours

The synthetic schedule starts with an accepted ocean forecast through hour 24. Renewals are due at age ten hours. For the prolonged velocity outage, northward speed is missing on the wet grid from hours 10 through 49 inclusive, except that the subset service itself fails at hour 13. Hour 50 receives a clean response. Each retry must still pass the original full assembly, time, freshness and publication checks.

| Elapsed hour | Control files | Control bytes | Probe files | Probe bytes |
| --- | ---: | ---: | ---: | ---: |
| 0 | 4 | 192,876 | 4 | 192,876 |
| 10 | 8 | 870,456 | 8 | 870,456 |
| 20 | 11 | 1,234,596 | 8 | 870,456 |
| 30 | 14 | 1,513,200 | 8 | 870,456 |
| 40 and 49 | 17 | 1,791,804 | 8 | 870,456 |
| 50 after publication | 4 | 354,444 | 4 | 354,444 |

Only one rejected file was retained. In the control, three other files arrived at each refresh deadline. The probe held those requests back. Both retained the original publication throughout the gap. By hour 25 the old product had no remaining future coverage. The clean recovery contained all 49 expected hours from hour 48 through hour 96, including 46 hours beyond recovery.

## Three policies

- **Control** runs the [registered ocean producer](../../../python/fdmr_runner/sea.py) with the existing retry and retention rules.
- **Priority** requests one due component that the ledger previously marked unusable on the mesh. If that request fails transport or registration, it stops. A response containing every time stamp can still lack usable field values, so this rule can continue requesting other files during a data outage.
- **Probe** also checks that first replacement on wet mesh nodes. It evaluates the supported column means and surface fields without substituting expired components. It reuses a passing file and its original time once. It defers the other requests on a failed screen. The full producer still checks compatibility across components.

Neither candidate can infer a previous failure from a service outage alone. The first outage must have left an explicit rejected component marker. Neither receives the future service schedule.

## All controls and outages

The values in each cell give control, priority and probe, in that order. Requests count dynamic subset attempts after the initial successful publication through recovery, including service failures. File counts are peaks after attempts that kept the previous product. They exclude temporary staging, metadata, the published output and the static grid. Ordinary reports the last scheduled refresh.

| Scenario | Requests | Peak files held | Hour recovered | Oldest selected check hour |
| --- | --- | --- | --- | --- |
| Ordinary | 20 / 20 / 20 | 4 / 4 / 4 | 50 / 50 / 50 | 50 / 50 / 50 |
| Missing velocity | 56 / 56 / 47 | 17 / 17 / 8 | 50 / 50 / 50 | 50 / 50 / 50 |
| Temperature service fails after a rejected sample | 56 / 47 / 47 | 17 / 8 / 8 | 50 / 50 / 50 | 50 / 50 / 50 |
| Temperature service fails from the start | 56 / 56 / 56 | 16 / 16 / 16 | 50 / 50 / 50 | 50 / 50 / 50 |
| Salinity gap and extending forecast | 55 / 55 / 37 | 26 / 26 / 8 | 40 / 40 / 40 | 31 / 31 / 40 |
| Salinity recovers while level service fails | 22 / 22 / 37 | 11 / 11 / 14 | 25 / 25 / 37 | 20 / 20 / 35 |
| Salinity recovery with one request allowed | 22 / 22 / 22 | 11 / 11 / 9 | 25 / 25 / 26 | 20 / 20 / 25 |
| Velocity outage with a day of history | 56 / 56 / 47 | 17 / 17 / 8 | 50 / 50 / 50 | 50 / 50 / 50 |

A later check timestamp alone is not evidence of better forecast skill. When the common window extended twice, all methods recovered at hour 40 with observations and predictions through hour 96. The original and priority methods correctly retained the older check at hour 31. The probe needed new downloads at hour 40. All had 56 hours left from recovery.

With a day of history, the probe's lower outage peak did not guarantee lower storage after ordinary pruning. It needed older data in a larger file, retaining 1,081,128 bytes against 974,208 bytes for the control. The tiny artificial grid and HDF5 format determine these byte counts. They cannot be scaled directly to production.

## When a second service fails

At hour 20 the control fetched a good level file despite a bad salinity file. When salinity returned at hour 25, level was still fresh. The probe had skipped level and had to wait until hour 37. That delay cut the remaining forecast from 71 hours to 59 and raised the peak from 11 files to 14. A one-request time budget also delayed recovery by one hour because the probe then needed more than a replacement salinity file.

The [additional guard](guard.json) was registered after the primary comparison. It changed only the form of the initial salinity outage. One bad sample at hour 10 was followed by service loss through hour 24. Both candidates now suppressed level at hour 20. Both recovered at hour 37 and made 37 requests, against hour 25 and 22 requests for the control. They also made 116 catalogue calls, against 68. These 75 guard attempts are separate from the 736 attempts in the primary comparison.

## Audit and limitations

The [registered plan](plan.json) and [timing details](schedule.md) establish the comparison. The [attempt table](attempts.csv) uses C for currents, S for salinity, T for temperature and L for level, in request order. The responses column counts transfers passing file and time checks, good excludes injected invalid values and failed counts no-response services by letter. The coverage count is checked on a new publication. A held attempt reports zero new hours and retains the earlier public end. The [summary](results.json) separates initial storage, request counts, service errors, transferred synthetic bytes, retained bytes and post-publication storage.

On every held outage attempt the prior product, retained source files and their earlier receipt times were checked. Reopening the actual flow and quality files verified all hours and all wet nodes. The first test of an ordinary level failed a provisional raw float comparison by up to 0.000006614 m. The [field format](../../../crates/fdmr-format/src/lib.rs) uses signed 16-bit quantization. The final guard allows half a bin over 65,534 intervals plus four float32 roundoff units against the known analytical inputs. The checks on complete coverage and time stamps stayed exact.

The provider and observations are synthetic. The subset service can fail while the catalogue is available. A full catalogue outage, concurrency, process interruption, archive cleanup after crashes and real-world storage pressure are outside this experiment. The model run uses no operating caches or provider calls. No claim about forecast error follows from these results.

## Reproduction

Use source commit `09d0fc6902d93c6a4c104b9246afa9932ac7e137` and this validation folder in the offline research environment with its matching native extension. The recorded run used Python 3.13.5, NumPy 2.5.5, h5py 3.16.0 and HDF5 2.0.0. The input hashes are in results.json. If only the marine runner has since changed, set `FDMR_SEA_BASELINE` to the exact original sea.py. Other source changes require the original checkout. All generated NetCDFs live in temporary directories.

~~~sh
D=tools/validation/sea_refresh_outage_20261230
OUT=$(mktemp -d)
export PYTHONPATH="$PWD/$D:$PWD/python/tests:$PWD/python:$PWD:$PYTHONPATH"
export FDMR_DATA="$OUT/unavailable"
export TMPDIR="$OUT"
python -B "$D/outage_series.py" "$OUT"
python -B "$D/starvation_guard.py" "$OUT/guard.json"
cmp "$D/results.json" "$OUT/results.json"
cmp "$D/attempts.csv" "$OUT/attempts.csv"
cmp "$D/guard.json" "$OUT/guard.json"
python -B -m pytest -q -p no:cacheprovider "$D/check_probe.py" "$D/check_receipts.py"
~~~
