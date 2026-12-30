# How a missing reading can disguise a spike

On 30 December 2026 we checked the California gauge reader using constructed observations. We compared an ordinary download with the same readings arriving after an empty page. These results measure agreement with the existing screening policy. No live gauge, forecast, reserved period or competitor contributed data.

A temperature sequence of 15, 30, 15, 15 degrees Celsius fails the existing three-degree spike check at the second hour. If only that hour is missing from local storage, the old retry stripped out its neighbors first. A single reading then passed. The opposite error also occurred. Removing the stored times from 15, 15, 30, 30, 15, 15, 15 left 15, 30, 15 and erased the first part of a sustained rise.

The first correction used the closest plausible stored reading exactly one reporting interval away on either side of each gap, from that source, station, sensor and requested chunk. Stored context can support screening without being written again. Existing readings, qualifiers and their original receipt times remain in the store. A normal page can still revise a reading. We retained the existing unit conversion, thresholds, missing markers and retry budget. The store has no reporting-interval field, so timestamps can only establish clock alignment. The screen still uses the closest plausible incoming samples even if those incoming samples are irregular. A missing neighbor cannot show by itself that a spike occurred.

A second failure appeared at a calendar-day overlap. A regular page supplied 17 degrees, followed by a retry returning 16 for that same previously unoccupied clock time. Neither observation had yet reached storage. The first correction kept the later reply. The final reader keeps the ordinary sample in either order and uses retry context only on gap fills. It screens the merged series once. The tests also retain a 1,000 NTU turbidity excursion and an exact three-degree rise. They confirm ordinary revisions get a fresh receipt, while old observations remain visible to the original time cutoff after a retry.

## Counts from the same final tests

| Reader | Focused tests passed | Cases that differ from the regular page | Extra readings | Supported readings lost |
| --- | ---: | ---: | ---: | ---: |
| Original | 51 of 65 | 1,368 | 1,368 | 144 |
| First correction | 63 of 65 | 0 | 0 | 0 |
| Final correction | 65 of 65 | 0 | 0 | 0 |

The sweep in [replay.py](replay.py) creates every six-tick sequence of 15 and 30 degrees. It checks the complete download against the spike rule and tests each incomplete cache containing the last two readings and only previously accepted values. Each scenario runs through single and batch requests with full and sparse replies at quarter-hour, hour and day intervals. Each of the twelve combinations contributes 530 cases. These are related tests. A single case can both add an unsupported reading and lose a supported one. Both corrections accepted exactly 12,312 fills across 6,360 trials. Every version preserved all 23,784 earlier receipts and used one additional call per simulated polling cycle. The calendar-day overlap is covered separately in the [focused cases](../../../python/tests/test_cdec_empty.py).

The sweep assumes a complete underlying series. It cannot establish that a real spike is faulty, show a field error rate, or reconstruct revised observations. Concurrent writers to the same series from independent calls were outside this test. The change is local to [the California reader](../../../python/fdmr_adapters/cdec.py). No historical data were rewritten.

## Reproduce offline from this revision

Use the project Python environment and run from the repository root. The original and intermediate readers are reconstructed in a temporary directory. The diff files transform the final reader into each earlier version. Each output includes the digest of the loaded adapter and driver. Disable the usual test path override for the two temporary copies. Otherwise the test suite prepends the current source tree and silently retests the final reader. An initial rerun made that mistake and is excluded from the table.

~~~sh
study=tools/validation/delta_cdec_screen_20261230
adapter=python/fdmr_adapters/cdec.py
scratch=$(mktemp -d)
export PYTHONPATH="$PWD/python"
python -m pytest -q -p no:cacheprovider python/tests/test_cdec*.py
python "$study/replay.py" > "$scratch/after.json"
cmp "$scratch/after.json" "$study/after.json"
for version in control first
do
  pkg="$scratch/$version/fdmr_adapters"
  mkdir -p "$pkg"
  cp python/fdmr_adapters/__init__.py python/fdmr_adapters/http.py python/fdmr_adapters/units.py "$pkg/"
  patch -s -o "$pkg/cdec.py" "$adapter" < "$study/to-$version.diff.txt"
  evidence=$version
  if [ "$version" = control ]
  then
    evidence=before
  fi
  PYTHONPATH="$scratch/$version:$PWD/python" python "$study/replay.py" > "$scratch/$evidence.json"
  cmp "$scratch/$evidence.json" "$study/$evidence.json"
  PYTHONPATH="$scratch/$version:$PWD/python" python -m pytest -q -p no:cacheprovider --noconftest python/tests/test_cdec*.py
done
~~~

Use LF line endings for byte comparisons. The earlier versions deliberately fail the [listed cases](checks.txt). The [registered plan](plan.md) records when the sweep and final overlap controls were added.
