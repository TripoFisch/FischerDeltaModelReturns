# When a river forecast is current and the offshore field is missing

On a first start with Copernicus Marine configured, the river could publish successfully while the map gave no warning that all offshore water was missing. The issue occurred when the ocean step was skipped or returned success without publishing. An actual failed step was already visible.

## What went wrong

The [driver](../../../python/fdmr_runner/drivers.py) can skip a reach because its toolbox is unavailable or its time budget has expired. The [cycle](../../../python/fdmr_runner/cycle.py) logs a skip without recording a failed command. It also omits an ocean reach from the publication arguments until it has a latest directory. The [publisher](../../../python/fdmr_runner/publish.py) previously had no failure or missing link to report in that situation. The [map message](../../../ui/src/ui/forecastStatus.ts) could therefore stay silent. A different problem arose when an empty latest directory existed. A diagnostic containing the local directory path failed to identify the reach to the map.

## Paired synthetic cycles

The test used 20 scenarios and the same inputs on both paths. For the eight cases with the standard sea ID and no publication, the original UI function gave a specific offshore warning once. The proposed producer supplied it all eight times.

| Scenario | Cases | Original warning | Proposed warning |
| --- | ---: | --- | --- |
| No toolbox, hourly, full or nightly | 3 | None | Offshore forecast unavailable |
| Insufficient time to start | 1 | None | Offshore forecast unavailable |
| Failed ordinary fetch and no toolbox | 1 | Generic | Offshore forecast unavailable, fetch failure retained |
| Interrupted offshore command returning 124 | 1 | Offshore forecast unavailable | Same |
| Partial staged file, exit zero and no publication | 1 | None | Offshore forecast unavailable |
| Empty latest directory with no receipt | 1 | Generic, path in index | Offshore forecast unavailable, reach ID in index |

The other twelve cases tested eight healthy or intentionally skipped configurations, a standalone ordinary fetch failure, two stale offshore forecasts and a differently named Copernicus reach. All of the healthy controls remained healthy, including a declaration without its configuration file, an unused configuration file and an intentionally disabled NOAA coast. The separate ordinary failure kept its generic warning. Both stale fields kept their original UTC times in the warning. The additional reach named shelf became explicitly degraded with a linked reach shelf problem. The current UI gives a generic warning for this name because its offshore text only recognizes sea.

No current runner exit code, executed step outcome, linked reach time or freshwater file changed between the original and proposal. The freshwater hashes come from reopening and checking every generated daily flow file. A separate three-cycle regression verified that the warning cleared on successful publication and stayed clear when the fresh link was reused. The old published index stayed byte-identical. Manual publication with no cycle log, hindcasts, a trial and a what-if remained healthy.

## Candidate and limits

Review the three additions in [proposal.py](proposal.py). The candidate identifies declared reaches using the Copernicus driver's kind, source matcher and configuration file. It checks scheduled publication coverage after reading the step log. A missing expected ID gets a linked reach problem unless the failure is already recorded. The candidate replaces the path in the empty-directory case only for the matching scheduled marine folder. No failed process is fabricated. Other diagnostic paths and unrecognized directory layouts are outside this test.

The fixture uses the public test-region geometry, wholly synthetic discharge and channel measurements, and a synthetic clock at 00:00 UTC on 1 January 2025. Providers, step exit codes, the version fingerprint and offshore metadata are simulated. No ocean current field is generated or verified. Every provider command is intercepted before execution. The actual scheduler cycle, driver selection, step recording, river calculation, publication and TypeScript status function run offline. Node evaluates the function using the three relevant index fields. Local filesystem paths in the baseline problem labels are replaced by a placeholder in the saved evidence. UI rendering and production behavior were not tested.

This study proposes a producer fix for review. It does not change the running model, the public website or the fetch policy. It cannot diagnose malformed existing receipts, provider recovery, peak forecast skill or incomplete ocean payloads that already have valid metadata.

## Reproduction

Use the source at `09d0fc6902d93c6a4c104b9246afa9932ac7e137` with this evidence folder, the matching Python environment including the native extension, and Node 22.17 with TypeScript stripping. Work offline from the repository root. The result includes SHA-256 hashes for the producer, consumer and test geometry. The English text SHA-256 was `15d89ca25fca4de8538a8fc3ae3c5beaa5cc734de414da36b139cd400d86c7d3`.

The replay accepts the exact original or the exact proposed publisher and verifies both hashes. For a later integration with different bytes, set `FDMR_OFFSHORE_PUBLISHER` to the preserved original publish.py from the recorded revision. An unrecognized file is refused. The two producer modules are loaded from temporary copies. Both run with the same local dependencies.

~~~sh
D=tools/validation/budget216_offshore_20261230
OUT=$(mktemp -d)
export PYTHONPATH="$PWD/$D:$PWD/python:$PWD:$PYTHONPATH"
export TMPDIR="$OUT"
export FDMR_DATA="$OUT/unavailable"
python -B -m pytest -q -p no:cacheprovider "$D/check_coverage.py" "$D/check_recovery.py"
python -B "$D/coverage_replay.py" "$OUT/replay.json"
cmp "$D/results.json" "$OUT/replay.json"
~~~

The comparison artifact is [results.json](results.json). The follow-on recovery, manual-mode and source identity checks are executable assertions in [check_recovery.py](check_recovery.py).
