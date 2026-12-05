# Martinez filtering and cadence experiment

The completed comparison is in [RESULTS.md](RESULTS.md), with every station
harm and the distinction between physical validity and predictive benefit.
[evidence-manifest.json](evidence-manifest.json) identifies the full archived
arrays, quality decisions, common masks, scores and execution log.

The five fixed branches in [plan.json](plan.json) change only Martinez's incoming
conductivity after each case origin. Initial transport state, hydraulics,
non-Martinez chemistry, geometry, dispersion and assimilation remain identical.
The old frozen branch must reproduce the preceding own-water EC-free trajectory
exactly before interpreting any new scores.

The contrasts separate ingestion history, filtering and observation cadence:

- Frozen input versus rebuilt hourly filtering retains the unresolved November
  revision/ingestion-history bracket.
- Rebuilt hourly filtering versus hourly range-only data measures removing that
  filter on the same new primary data.
- Hourly versus 15-minute range-only data measures cadence with the same hard
  checks and instantaneous hold operator.
- Native 15-minute gap-aware filtering versus range-only data brackets the
  inherited filter's effect without claiming every retained point is valid.

The 500 uS/cm threshold is inherited, not calibrated here or independently
validated. The candidate applies it only when both hard-valid neighbors are
exactly 15 minutes away. Every raw flag, missing/range failure, spike decision
and filled native slot is recorded. Nonblank provider flags stop the replay
because their semantics are not established; blank flags remain preliminary.
Range-only branches retain spike suspects as diagnostics. This is not a complete
QARTOD implementation or an automatic production correction.

The unchanged filling pipeline bridges retained observations linearly over at
most six hours, then carries forward across longer gaps. Six hours is **not** a
maximum carry duration. Fill ages and neighboring observation times are saved.
Prepared instantaneous values are held on the five-minute solver clock; no
fitted lag, concentration multiplier or target-derived threshold is used.

`boundary.py` implements the research preparation and independently computes
Martinez entering/exiting water from channel, pool, external and bank ports.
`run.py` records the actual incoming EC-volume integral, substep-integrated
outgoing EC-volume, final inventory and numerical residual. The independent
input increment must match the transport counter difference. EC-volume is a
proxy, not kilograms of salt.

Run the actual tested native module and source in a bounded one-CPU/8 GiB job:

```sh
export PYTHONPATH="$RUNTIME:$SOURCE/python"
python "$SOURCE/tools/validation/martinez_filtering/run.py" \
  --frozen /srv/fdmr-compute/salinity/frozen-20261204 \
  --consistent /srv/fdmr-compute/salinity/consistent-20261204 \
  --matched /srv/fdmr-compute/research/budget-salinity-20261204d/results/salinity-matched-reference \
  --primary /srv/fdmr-compute/research/budget-salinity-20261204d/boundary-observations \
  --out "$RESULTS"
python "$SOURCE/tools/validation/martinez_filtering/score.py" --out "$RESULTS"
```

Completed cases can be reused only with identical declaration and trace hashes.
All four must complete before scoring. Preserve GEFS collection and restore the
worker on success or failure; an initial 30-minute `TimeoutStartSec` bounds the
oneshot job. Official deployment and release remain separate from research.

The controls use four reused known-forcing cases. Model-only and causal-baseline
panels each retain a shared station/time mask; their supports can differ and
must not be directly paired. All daily, station, regional and tidal harms remain
visible. Passing the fixed reporting gates supports prospective evaluation,
not operational 14-day forecast skill or production acceptance.

The independent audit uses no research scoring functions. Extract the case
artifacts into a directory named `martinez-filtering`, place
[audit_martinez.py](audit_martinez.py) in its parent directory, and run it with
NumPy available. [independent-audit.json](independent-audit.json) records all
checks and the explicit float32 rounding tolerance for the water-only diagnostic.
Executed code and original totals were preserved; a future implementation should
accumulate diagnostic water sums in float64.
