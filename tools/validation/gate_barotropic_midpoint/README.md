# Fixed-coefficient barotropic midpoint prototype

This standalone Python/NumPy/SciPy experiment tests a pressure/continuity
operator with a common energy metric under changing timesteps. It changes no
native solver, production default or regional forecast. The full native
hydraulic diagnosis remains in `../gate_hydraulic_diagnostic/`.

All 30 graph cases and the separate oscillator satisfy the frozen checks.
The midpoint update conserves energy to rounding error, but the retained
native clocks still produce large phase/state errors. Read [RESULTS.md](RESULTS.md)
for every control and limitation. No passive transport stage was run.

## Offline reproduction

Download **every file linked in this notebook record**, preserving the relative
paths listed by `manifest.json`. Browser-served `.py.txt` downloads must be
saved under their original `.py` names. Gzip fragments are ordinary downloads;
do not manually concatenate their compressed wrapper bytes.

```
python tools/validation/gate_barotropic_midpoint/reproduce.py --output NEW_DIRECTORY
python -m unittest discover -s tools/validation/gate_barotropic_midpoint -p "test*.py" -v
```

The first command verifies the package, decompresses and joins every raw
fragment, checks all 92 source result files, reruns the independent auditor,
and compares the implementation with the reviewer's unchanged pre-outcome
closed-form oracle. It writes only to a new output directory. NumPy and SciPy
are required; network access and a native binding are not required.

To regenerate the manufactured matrix separately, use
`python tools/validation/gate_barotropic_midpoint/run.py NEW_RESULTS_DIRECTORY`,
then `python tools/validation/gate_barotropic_midpoint/audit.py NEW_RESULTS_DIRECTORY NEW_AUDIT.json`.
This is a new numerical execution, separate from offline restoration.

## Provenance and failure retention

`PLAN.md`, source archive, scorer and all eight native clock segments were
frozen before the new matrix. The original native trace and witness hashes
are in `clocks/clocks.json`; their full bytes are already published with the
hydraulic diagnosis. A terminal 89100–89424-second segment is a separate
fresh initial-value problem, never joined across the missing interval.

`evidence/source-a.tar.gz` preserves exact executed source. A directory
ownership failure occurred before execution. All numerical cases then ran
once. Two scoring attempts failed at JSON serialization of NumPy boolean
flags. The final auditor converts those flags to built-in booleans; equations,
metrics, tolerances, selection and raw results are unchanged. Exact earlier
auditors, logs and hashes are retained in `evidence/lineage.json` and its linked
files. The later packaging, oracle-comparison and plotting code is identified
separately by the public manifest.

The successful numerical batch used 13.51 CPU seconds and 138.0 MiB peak
memory, within the declared 2 CPU / 6 GiB / 0 swap research reservation and
1800-second wall limit. Serialization-corrected scoring used 1.05 CPU seconds.

## Suggested integration note

A separate fixed-positive-coefficient midpoint graph prototype preserves a
single quadratic energy metric on the retained changing clocks and passes
explicit boundary-work and water-ledger checks. This resolves the linear
variable-step stability mechanism only within that manufactured scope.
Phase refinement is second order, and coarse-clock phase/state errors remain
large. Nonlinear changing depth, stratification, wet/dry limiting, momentum
advection, friction and coupling to native Layered Gate remain unimplemented
and unvalidated by this package.
