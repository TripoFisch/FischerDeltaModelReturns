# Matched raw QUAL reference and observation operators

This experiment compares the recovered DSM2 QUAL output with our transport on
the same archived HYDRO and our expanded own-water path. Four reused windows,
eight fixed stations, compatibility gates, two matched-support panels and causal
baselines were declared before reading the new scores in [plan.json](plan.json).
The experiment does not change production physics or observations.

`run.py` verifies the recovered file hash, original resolved QUAL echo, source
file contents, initial clock, output locations and instantaneous sampling. It
checks the original portable HYDRO against the relocated copy dataset by
dataset. Only documented operating-rule file-path relocation is permitted;
forcing files retain their package hashes. The original log links the historical
HYDRO path and records normal completion. This is substantial run provenance,
but it is not cryptographic attestation of the original execution.

Every raw DSS read must return status zero, its requested count, EC units
(`UMHOS/CM` or `US/CM`, numerically equivalent) and `INST-VAL`. Every selected
model must cover all 1,344 declared quarter-hours. Collocated output aliases
must agree exactly. The existing attribution traces retain their signature and
observation/reference parity receipts.

`score.py` records two panels independently:

- The three physical model paths use the same available observations.
- Those same paths plus persistence, preceding 25-hour mean and repetition of
  the previous 24 hours use a second common mask. Baseline gaps can reduce this
  support, so scores from different panels are not directly paired comparisons.

The controls use observations timestamped at or before the origin. They are
causal in event time but use a latest-revised historical database. The free
models have no held-station initialization but have known future forcing. These
information differences prevent an operational forecast interpretation.

All station, day and regional harms are retained. A daily mean requires at least
48 common quarter-hours. The fixed semidiurnal fit is descriptive and never
shifts the predictions. EC-volume inventory is a proxy, not kilograms of salt.

Run with the actual native module and its tested Python source:

```sh
export PYTHONPATH="$RUNTIME:$SOURCE/python"
python "$SOURCE/tools/validation/salinity_matched_reference/run.py" \
  --frozen /srv/fdmr-compute/salinity/frozen-20261204 \
  --package /srv/fdmr-compute/salinity/package-20261204 \
  --closure /srv/fdmr-compute/research/budget-salinity-20261204d/qual-closure \
  --qual /srv/fdmr-compute/research/whole-system-20261204c/reference-qual.dss \
  --attribution /srv/fdmr-compute/research/whole-system-20261204c/results/salinity-attribution \
  --out "$RESULTS"
python "$SOURCE/tools/validation/salinity_matched_reference/score.py" --out "$RESULTS"
```

Use a fresh output directory and retain the declaration, compatibility receipt,
all event receipts and arrays, final scores and shared masks. Only one bounded
CPU/8 GiB job runs at a time. The precipitation/weather collector remains active.
Tests are in `python/tests/test_salinity_matched_reference.py`.

The separate primary-observation audit retains current station metadata, raw
CDEC responses, units, flags and retrieval hashes. A match to MRZ readings tests
ingestion; it does not establish that one sensor is the correct depth-averaged
boundary. Emmaton station placement and sensor identity are checked before
storage or mixing changes. No score-selected time shift, source multiplier or
vertical averaging rule is adopted.
