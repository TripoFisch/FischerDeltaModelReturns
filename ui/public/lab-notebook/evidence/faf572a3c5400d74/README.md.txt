# Why scheduled California gauge requests can miss recovery

30 June 2026 is the simulated polling date. The study was registered and run on 30 December 2026 UTC. All observations, service answers and clocks here are synthetic. Tests use the hourly cycle arguments, actual fetch planner, real host queue and an in-memory database. They do not launch the system timer. The study changes no recurring code or region settings.

## The missing overlap

An established river series ends at 21:00 California standard time. At 00:05 the [hourly planner](../../../python/fdmr_runner/cycle.py) calls the [fetch planner](../../../python/fdmr_runner/fetch.py) for the last 16 days. The ordinary incremental request starts at 21:00:01 because the cache already covers the start of the period. If the service replies with a valid empty list, the [existing empty-page check](../../../python/fdmr_adapters/cdec.py) needs two consecutive observations **inside** the requested window. In this case there cannot be any. Grouped map requests retain an hour of overlap. That is enough for a complete hourly or quarter-hourly clock. The daily group has only one reading in that span.

The [first study](plan.md) uses the actual gauge, station, Delta feed and map request planners. It substitutes synthetic configuration, an in-memory store and a local response fixture. It supplies the hourly cycle arguments and runs the host queue. Clocks and sleeps are simulated. Both temporary readers check up to two earlier local reporting ticks after an empty success, without moving either end of the request. Only an aligned, plausible and unit-compatible pair qualifies. The immediate reader waits for one missing tick. The grace variant requires two due ticks on the newly eligible feeds. Both retain the existing cooldown. On a retry only one extra local tick may support screening at the left edge. No earlier time becomes writable.

## Separate queues

Each row below has its own polling cycle and available reservation. The service returns no rows at first and would supply the missing measurements on the next identical request. The counts are recovered readings for a single simulated instant.

| Route | Due readings | Current reader | Immediate or grace |
| --- | ---: | ---: | ---: |
| Hourly river gauge | 3 | 0 | 3 |
| Quarter-hour river gauge | 12 | 0 | 12 |
| Daily river gauge | 3 | 0 | 3 |
| Hourly station | 3 | 0 | 3 |
| Hourly Delta input | 3 | 0 | 3 |
| Three hourly sites together | 9 | 9 | 9 |
| Three quarter-hour sites together | 36 | 36 | 36 |
| Three daily sites together | 9 | 0 | 9 |
| **Total** | **78** | **45** | **78** |

The current reader used 10 calls and both variants used 16 for these eight independent queues. They made identical ordinary requests and preserved the original 12,172 simulated stored observations, flags and receipts across these tests. A separate spike test substituted an isolated 30 degree reading at the first new time of every series, between 15 and 16 degrees Celsius. The candidates retained 64 readings and rejected all 14 spikes. When the service answered on the first try, all versions wrote the same 78 new readings and refreshed the same 15 ordinary records in the overlapping map queries. No extra query was made for a complete cache, unknown history, misaligned timestamps, an old series ending before the retained window, or a populated partial reply.

## Shared queue and recurring cost

One site can consume the process reservation before more sites get a turn. In a single queue, the hourly river gauge displaced three hourly map sites. The immediate and grace readers recovered three readings instead of the original nine. When only one new river reading was due, immediate recovery displaced nine for one. Grace preserved the existing group in that case. Across 90 fixture combinations, the immediate approach lost some readings at previously supported sites in three cases. Grace did so in two. **Both fail the selection rule.**

The [follow-up](queue-plan.md) left ordinary priority intact. Only a newly eligible check was deferred. The reader retained an original request and rechecked the local evidence and reservation at the end of the same host queue. We compared keeping the first eligible request with keeping the request covering the most sites. Neither split a batch, moved a request date, or displaced a control recovery across 156 scenarios. The immediate grace policy lost previously supported readings in six scenarios in this larger set. In one case it traded nine hourly readings for nine daily readings, a change that a total count alone would hide.

| All listed requests initially empty | Current | Immediate grace | End of queue, first | End of queue, most sites |
| --- | ---: | ---: | ---: | ---: |
| Hourly gauge then three hourly sites | 9 | 3 | 9 | 9 |
| Hourly gauge then three daily sites | 0 | 3 | 3 | 9 |
| Quarter-hour gauge then three daily sites | 0 | 12 | 12 | 9 |

When only the first request was empty and the hourly map group responded, the deferred reader added three observations without losing any of the nine ordinary batch readings. More sites did not always give more readings. Neither count determines which missing observations matter most for a forecast.

A process-local cooldown resets on each separate hourly launch. In the simulated full-day outage, an isolated hourly gauge generated 24 calls under the current policy and 48 with either deferred check, all unsuccessful. With an existing hourly map batch also down, all versions made 72 calls across 24 launches, including 24 probes. Keep the candidates local. Before a change to recurring operations, test a persistent daily retry limit against repeated outages and check how often the same response actually recovers under normal service timing. No test here establishes a live outage rate or forecast improvement.

## Reproduce from the repository root

Use the project Python environment. Run each script as a file so it imports the matching local fixture. Warnings about an unavailable page during simulated outages are expected.

~~~sh
export PYTHONPATH="$PWD/python"
study=tools/validation/delta_cdec_recurring_20261230
results=$(mktemp -d)
python "$study/replay.py" > "$results/immediate.json"
python "$study/deferred.py" > "$results/deferred.json"
python "$study/checks.py" "$results" > "$results/checks.json"
for result in immediate deferred checks
do
  cmp "$results/$result.json" "$study/$result.json"
done
~~~

The [first fixture](replay.py) tests 90 scenarios and three reader versions. The [queue experiment](deferred.py) tests 156 scenarios and four versions plus 192 independent launches for the day-long outage. The [comparison](checks.py) verifies matching ordinary request digests, unchanged ordinary handling, no more than one extra request in the simulated 120-second reservation period, receipt protection and per-site displacement. The [summary](checks.json) records the source hashes. The full [first results](immediate.json) and [queue results](deferred.json) retain counts by scenario, version and site. The recent case moves the individual river series forward, leaving the group overdue for a contention test. The one-late case moves every site forward. The mock returns measures on its second call unless testing an outage or a deliberately ordinary or partial answer.

A digest identifies each original set of synthetic request URLs. The local fixture also rejects a changed URL on the second call. These tests simulate one short serial host queue per invocation. Real fetches can last beyond a reservation period. Old interior holes behind an advancing cursor remain unaddressed. No private data, real measurements, reserved dates or production systems were accessed.
