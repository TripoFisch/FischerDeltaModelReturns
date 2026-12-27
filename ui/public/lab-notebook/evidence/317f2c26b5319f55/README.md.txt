# Can late readings fill holes in the water temperature record?

**In a simulation, a daily search recovered all 33 missing hours
in Portland.** Across all eligible thermometers, the test recovered
34 of 35 possible hours with two hours of delay. With six hours it
recovered 33. We left the runner, its data and all forecasts alone.

The [study plan](protocol.md) was recorded December 27 UTC on
`c0992092dba56e9cf40cfc0ba4414fa82eaa43da`. We knew about the
Portland discrepancy from the [regional audit](../auburn_temperature_20261227/README.md).
This checks a way to get better measurements for verification and
future model runs. It does not measure better forecasts.

## Which gaps would we have caught?

We screened every explicit USGS water temperature request in the
nine regions for December 1–25. Fourteen of 17 sites had a single
instrument and no excluded rows in the stored hourly snapshot.
Auburn has no such thermometer. Two California sites had several
instruments, so this rule left them out.

The [fetcher](../../../python/fdmr_runner/fetch.py) can ask for data
starting at the latest reading already present. That misses older
holes. In a simulation with the archived gaps, the alternative
looked once a day for gaps between two readings, between 24 hours
and seven days old. It asked for the span of those gaps only. We
required the recorded version to have been modified at least two
or six hours before that check. We kept every stored time, including
one Portland reading absent from the later agency file.

| USGS site | Possible additions | With 2 h delay | With 6 h delay | Query windows per scenario |
|---|---:|---:|---:|---:|
| 14211720, Willamette at Portland | 33 | 33 | 33 | 5 |
| 11446980, American River below Watt Avenue | 2 | 1 | 0 | 12 |
| Other 12 eligible sites | 0 | 0 | 0 | 0 |

The simulated December 17 midnight UTC check found the Portland
versions. Each scenario used 17 request windows spanning 211
hours in all. The largest covered 62 hours. Twelve windows for
two gaps on the American River show why we need to monitor the
cost. [The detailed record](gaps.json) includes each proposed
window, unresolved times and the exclusions. Hour zero is
December 1 at 00 UTC.

These are windows we would search under the assumed gaps. We had
only the final archive of qualifying times. Ordinary late arrivals
could have produced temporary gaps and extra queries. An agency's
modification time does not establish when a reading first appeared
or when a request would have succeeded. We have no evidence that
this would have changed a published model issue.

## Protecting the original readings

We tested an overlapping response with a conflicting value in two
disposable, in-memory copies of the [store](../../../python/fdmr_store/__init__.py).
A regular replacement changed the receipt time, leaving one of the
two original observations visible to a query using the earlier
cutoff. A separate insert for missing times preserved both original
rows. The new observation appeared only at the simulated receipt
time. A repeat added nothing. This does not change any snapshots
already archived separately. A real deployment would also need a
policy for legitimate revisions.

The test met the thresholds for a future read-only trial. Leave
automatic repair disabled. We made no external requests in this test.

## Reproduce

With Python 3.11 or later run `python -B gap_screen.py` from this
directory to repeat both checks. Add the original regional archive
directory as an argument to repeat source validation. The input
filenames and checksums are in [the original capture](../auburn_temperature_20261227/regional.json).
The [offline tests](../../../python/tests/test_thermal_gaps.py)
check timing, flags, duplicate handling, receipts and both decisions.
