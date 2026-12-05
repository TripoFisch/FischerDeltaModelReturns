# Emmaton transport resolution and observation operators

Completed outcomes, regressions and reproduction evidence are in [RESULTS.md](RESULTS.md).

This is a frozen numerical diagnostic, not a calibration or production change.
It uses original archived HYDRO water and QUAL concentration inputs continuously
from August 4 to December 1, 2026. The four reused observation windows and eight
stations remain those in `salinity_matched_reference`. Known future water and
revised observations do not establish forecast skill.
The prior observation arrays are retained, including their original Port Chicago
support. The parallel Martinez quality-control intervention is a separate
experiment; it is not silently combined with numerical refinement here. Known
observation-quality limitations also apply to these all-station reality scores.

`freeze.json` records plan SHA-256
`6239097909961963501a25cb3a64f0369e3079f3c53f0e4d74505b62131a3530`
at 2026-12-05 02:00:34 UTC, before new numerical or replay outcomes. Fixed cases:

| Case | Nominal cell length | Courant limit |
|---|---:|---:|
| baseline | 200 m | 0.9 |
| time_half | 200 m | 0.45 |
| time_quarter | 200 m | 0.225 |
| space_half | 100 m | 0.9 |

Channel length, connectivity, DWR dispersion lambda, old geometry, external
concentrations, prescribed land flows and zero initialization are unchanged.
The actual number of cells is rounded as in the existing implementation. A
smaller Courant limit controls adaptive transport substeps, not the 300-second
archived water or concentration cadence. Two spatial resolutions cannot prove
asymptotic convergence.

## Endpoint source audit

The v8.5.1 source tag resolves to commit
`c7e9f0cf812edb0bf42bc299b27d36aa626c5210`. Its version matches the recovered
QUAL executable label; this is not cryptographic proof of its exact build.
The archived source files and receipt are under `source/`, retaining their
original license headers.

[QUAL channel output](https://github.com/CADWRDeltaModeling/dsm2/blob/c7e9f0cf812edb0bf42bc299b27d36aa626c5210/dsm2/src/qual/get_output.f90#L177)
at a channel's downstream end returns the final channel parcel concentration.
The separate `node_qual` routine returns the mixed junction concentration.
[INST-VAL storage](https://github.com/CADWRDeltaModeling/dsm2/blob/c7e9f0cf812edb0bf42bc299b27d36aa626c5210/dsm2/src/hydrolib/store_outpaths.f90#L110)
uses the current output at the aligned interval end; PER-AVER/PER-CUM use a
different accumulation branch. The recovered records are INST-VAL at 15 minutes.

Our `Transport.at(channel, length)` instead returns `cn`, the mixed junction.
It is computed during the last transport substep. TVD reconstruction can include
time centering: it is inaccurate to label this simply a whole-substep delay.
The linear-profile control measures this temporal operator independently.
The Gaussian reversal controls distinguish finite-volume transport error from
added junction error, and test the existing dispersion law without fitting it.

The experiment saves both ordinary outputs and adjacent end-cell averages at
existing endpoint targets. Interior targets retain their ordinary interpolation.
End-cell averages are neither exact point observations nor identical moving
parcels. This panel tests operator sensitivity without changing conserved state,
forcing, station positions or clocks. Emmaton is channel 495 at 4,177 feet.

The ordinary operator is also used by archived-water station output
(`qual_driver.py`), own-water output (`shadow_transport.py`), assimilation
(`transport/assimilate.py`) and the generic network's station and gate-control
paths (`open_network/__init__.py` and `salt.py`). Changing it globally could
alter controls and assimilation. This experiment changes none of those callers.
Previous matched scores remain valid comparisons of published output paths;
their extra error must not all be assigned to transport dynamics before this
operator distinction is assessed.

## Gates and reproduction

The first attempt stopped at baseline record 289 before field scoring: raw
EC-volume residual was -0.617650518, normalized 1.48045e-8, exceeding the
declared 1e-8 interval threshold. An independent reconstruction of the archived
nonboundary water imbalance times integrated node concentration gives
-0.617650524; the remaining absolute difference is 5.70e-9. The volume-floor
term is zero there. `amendment-1.json` preserves this failure and adds explicit
water-imbalance and actual floor terms to the diagnostic ledger. All raw
residuals and failures remain reported. The unchanged 1e-8 threshold applies
to the unexplained remainder; the weekly raw 1e-6 gate remains unchanged.
This explains imposed water inconsistency; it does not make the raw system
conservative. No model state, flow or concentration is corrected. Tests retain
an intentionally unexplained inventory error that must still fail.

Each interval checks all concentration and volume arrays, positivity, inventory
closure and the substep ceiling. Every seven-day continuation checks inventory
closure. Complete model arrays are mandatory; failed cells or samples cannot
shrink observation support. The baseline must reproduce the entire previous
prescribed history exactly, then each matched event exactly. All four cases and
raw QUAL share each station's finite nonnegative observation mask. Both operator
panels must have identical masks. Results retain every station/day/regime harm,
daily means, bias, raw and centered RMSE, fixed harmonic diagnostics, differences
from QUAL, final volume-weighted channel inventories, and analytic errors.
EC-volume is a conductivity proxy, not kilograms of salt.

Use a fresh source checkout and fresh output directory. A prepared declaration
hashes inputs, code, runtime, baseline receipts and cached concentration series.
Run each branch in a separate process so its Courant setting cannot leak into
another branch. The existing compute Python environment supplies numpy, h5py,
scipy and the tested native `fdmr_py` runtime. No rebuild is needed.

```sh
export PYTHONPATH="$NATIVE_RUNTIME:$SOURCE/python"
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1
cd "$SOURCE"
PY=/home/fdmr/venv/bin/python
$PY -m pytest python/tests/test_emmaton_transport.py -q -p no:cacheprovider
$PY tools/validation/emmaton_transport/run.py --out "$OUT" --prepare \
  --frozen /srv/fdmr-compute/salinity/frozen-20261204 \
  --reference /srv/fdmr-compute/research/budget-salinity-20261204d/results/salinity-matched-reference \
  --prescribed /srv/fdmr-compute/research/river-salinity-20261204b/results/salinity-exchange/prescribed
$PY tools/validation/emmaton_transport/run.py --out "$OUT" --analytic
for branch in baseline time_half time_quarter space_half; do
  $PY tools/validation/emmaton_transport/run.py --out "$OUT" --branch "$branch"
done
$PY tools/validation/emmaton_transport/score.py --out "$OUT"
```

The coordinator schedules this after Martinez. Following the user's increased
compute allowance, the preparation and baseline gates remain serial, then the
three refinements may run concurrently with disjoint branch outputs and immutable
sources. Each scientific child is capped at one CPU and 8 GiB (24 GiB combined),
with `Type=oneshot` and `TimeoutStartSec=2700`; the normal worker must be restored
only after all children finish or stop, and GEFS collection is retained.
Prior uninstrumented
full-history prescribed replay took 142.7 CPU seconds. Estimated total is 15–30
minutes, with a 45-minute hard cap. Timing and actual resource use will be recorded,
including failures. No result or setting is promoted automatically.
