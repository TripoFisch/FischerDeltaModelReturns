# Moving the tests off their original schedule

The [joint warning](../budget216_innovation_20261230/README.md) was frozen before testing every timing opportunity outside its original four checkpoints. No measurement, prior history or unperturbed forecast changes. These are alternative one-sample inputs to a detector on the same open hydrographs. They are not independent observed instrument failures.

## What the pooled figures hide

| At least 5 m³/s difference | Changed | All detected | New alerts only |
| --- | ---: | ---: | ---: |
| Tenfold | 254,948 | 254,880 | 254,844 |
| Imposed zero | 194,799 | 194,460 | 194,437 |
| Half | 135,404 | 134,762 | 134,749 |
| 25% high | 111,775 | 108,426 | 108,420 |

These are from 257,137 unscheduled advances on the uniform 15-minute clock. New alerts remove credit for warning on an input that already triggered without a perturbation. Only the joint rule passed every original group and burden check and the additional requirement for distinct new detections.

At Freeport, 9,133 of 9,347 substantial zero substitutions were detected. Only 77 of the 163 near an observed crossing were detected. Across all stations, 183 of the 441 changes at less than one quarter of the prior flow scale were detected. These are difficult circumstances, even though the [three misses on the original schedule](../budget216_misses_20261230/README.md) had no crossing nearby. Crossings used actual observations within two hours either side of the case after classification. A later sign change is not information the alert can use.

On the surviving-write clock 5,353 opportunities were outside the original challenge, and 4,565 of 4,566 substantial zeros were detected. The single miss had no earlier measurement available at Vernalis. No surviving-clock opportunities covered crossings. The apparent high aggregate detection is insufficient reason to label a suspect input erroneous.

The evidence preserves every control, all perturbation counts including low changes, the earlier schedule exclusion, and timing diagnostics. Preserve a separate missing-history status. The joint alert may prompt review but cannot censor, downweight or edit any measurement.

## Reproduction

Use the [preceding setup](../budget216_innovation_20261230/README.md) with the same original frozen inputs and a fresh private output location.

~~~sh
BO=$V/budget216_offclock_20261230
export PYTHONPATH="$PWD/$BO:$PYTHONPATH"
python -B -m pytest -p no:cacheprovider -q "$BO/check_offclock.py"
python -B "$BO/offclock_cases.py" "$REF" "$OUT/offclock.json"
cmp "$BO/results.json" "$OUT/offclock.json"
~~~
