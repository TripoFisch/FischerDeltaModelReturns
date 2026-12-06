# Salinity contest: frozen prospective predictions and an August conditional check

This experiment keeps three evidence classes separate:

1. A new research forecast at **2026-12-06 03:00 UTC**, using an operational
   forcing bundle and observation versions copied before origin. Free,
   once-initialized and native-boundary branches are frozen independently. The
   source run ends at December 19 08:00 UTC: **13 days 5 hours**, leaving 19 hours
   of the requested 14-day horizon unavailable. Verification is pending.
2. Already activated default/own-solver predictions from the production ledger,
   copied at 02:33:04 UTC. Their actual nominal issue is December 5 21:15 UTC and
   activation is 22:24:41 UTC. A future cohort gate at December 6 04:00 UTC does
   not turn them into newly issued 04:00 forecasts.
3. An August 18–September 1 conditional hindcast, selected by coverage before
   model outcomes. It uses known future forcing and revised observations. This
   window is outside the six recent case comparisons, but earlier rolling
   assimilation may have exposed August; it is **not an untouched holdout**.

See [RESULTS.md](RESULTS.md) for both improvements and harms. No production
setting, localization, geometry or station operator is changed.

## Protocol and availability

[plan.json](plan.json) fixes the selection, branches, metrics and common support.
[launch-plan.json](launch-plan.json) separately declares the new prospective
origin and boundary forecast before its target times. Every physical branch
uses identical own hydraulics and seven days of own-water warmup. Initialization
uses the existing 25-hour, 10-km, log-space settings exactly once at origin;
held stations are excluded by both identity and location. Collinsville is the
existing **CSE** experiment station. The ledger's **CLL** identity is distinct
and is never substituted.

Observation inputs must be finite, 0–60,000 µS/cm, have a blank qualifier, be
timestamped no later than origin minus 30 minutes, and have been stored by the
actual source capture. An initialized station needs a newest accepted reading
no more than one hour old. Historical revised data cannot reconstruct this
availability; that limitation is explicit instead of backdating fetched times.
Blank provider flags remain preliminary, not independently approved QA.

The native prospective boundary uses MRZ sensor 100 at 15-minute cadence. It
applies the existing gap-aware 500 µS/cm neighbor check, then repeats the prior
24 hours in exact UTC phase. **Every template slot uses the earlier retained
raw observation, with age at most six hours; no first-value backfill.** The
original boundary remains unchanged through origin. This candidate changes the
forecast boundary time pattern as well as cadence compared with the operational
hourly boundary, so it is not a pure cadence attribution. The historical branch
instead uses known future MRZ native observations with the earlier declared
gap-aware preparation; it is a conditional diagnostic.

Persistence, exact previous-24-hour repeat, and preceding-25-hour mean are
constructed from the same accepted pre-origin versions. Persistence expires
after one hour; the mean needs 50 readings. Latency leaves some repeat phases
unsupported. All six compared branches use **one identical station/time mask**.
Missing baselines are never filled to enlarge support. Quarter-hour MAE/RMSE/
bias and daily-mean absolute error are separate metrics; daily means need 48
shared readings. Western, interior, each station, each day and lead bands retain
all harms. No unelapsed target is scored.

## Reproduction

The public evidence contains raw selected observations/flags/fetched times,
native provider responses, model predictions, baseline arrays, support masks,
all scores and harms, declarations, source hashes, failed attempts and logs.
Large HDF5/DSS closures and original complete source archives remain on the
owned compute host at
`/srv/fdmr-compute/research/salinity-contest-20261206v`; the public bundle
reproduces scoring, not a standalone physical run without those inputs.

With NumPy available:

```sh
python tools/validation/salinity_prospective_contest/audit.py --check \
  tools/validation/salinity_prospective_contest/evidence/results-s2
python tools/validation/salinity_prospective_contest/score_issued.py \
  tools/validation/salinity_prospective_contest/evidence/issued-capture.json \
  /tmp/salinity-issued-reproduction
python -m pytest python/tests/test_salinity_prospective_contest.py -q
```

The audit is read-only by default; `--check` and `--no-write` make that explicit
for CI. A new audit receipt can be requested with `--receipt /new/path.json`;
the command refuses to overwrite an existing receipt. The original compute
receipt and its executed audit source remain retained independently of later
local or CI rechecks.

Required NPZ arrays are materialized once and both archives are closed before
the unchanged independent scalar checks. The optimized full CLI audit took
0.449 seconds locally, including Python startup and imports, reproducing all
36,918 checks without modifying any frozen result. The earlier CI command took
194.497 seconds on different hardware/runtime; those measurements do not isolate
a speedup ratio. Timing and source hashes are in
`evidence/audit-performance.json`.

The physical August replay uses the retained frozen closure:

```sh
PYTHONPATH="$CODE/python" /home/fdmr/venv/bin/python \
  "$CODE/tools/validation/salinity_prospective_contest/run.py" \
  --frozen /srv/fdmr-compute/salinity/frozen-20261204 \
  --primary /srv/fdmr-compute/research/budget-salinity-20261204d/boundary-observations \
  --out "$FRESH_RESULTS"
```

For prospective reproduction use the immutable `code-s5` and the retained
operational package, not a newly downloaded or overwritten source. The
`prospective.py` launch refuses source captures after origin. It also records
actual prediction completion so a late result can never claim earlier issuance.
The saved generic trace filename is `retrospective.npz` in each result folder;
classification comes from the separate receipts, not that shared implementation
filename.

For later verification, `capture_verification.py` reads the runner's current
observation store through a read-only transaction and emits JSON to stdout.
Archive that output as a new file; never overwrite an earlier verification.
Then run:

```sh
python tools/validation/salinity_prospective_contest/verify_future.py \
  /path/to/prospective-results-s5 /path/to/new-verification.json \
  /path/to/new-score-directory
```

The verifier checks the immutable prediction hash and accepts only exact target
timestamps later than both origin and prediction completion, no later than the
verification capture, and stored by that capture. Pending days remain pending.
No automation or production service was installed.

The separately declared primary CDEC baseline capture completed at **02:58:48
UTC**, before the same 03:00 origin. It restores 9,845 available future
predictor pairs across all eight held stations; those are not verified outcomes.
Keep the original store-baseline results and supplemental results separate. Add
`--baselines /path/to/baseline-primary-s6` to the verifier command for the
supplemental version. Its capture deadline, prediction hash, baseline hash and
exact station/time support are checked before scoring.

## Execution and preserved corrections

Numerical jobs use `fdmr-research-hour.slice`,
`EnvironmentFile=/etc/fdmr-research.env`, one numerical thread, one CPU per job,
8 GiB for a physical run and 1 GiB for audits/tests, zero swap. Concurrent
declared memory stayed within this workstream's 10 GiB reservation. The live
runner was read/copied only; model jobs ran on `bay-model`.

The input-only screen initially used CLL instead of configured CSE and rejected
all historical origins. [amendment-s2.json](amendment-s2.json) preserves the
identity correction before model outcomes. Prospective s3 stopped before branch
output because the native forecast lacked its origin anchor; s4 fixed that
clock support. Peer review then caught a dense-grid gap-age check and a bridge
rule inconsistent with the declared raw carry template. The s5 repair uses raw
timestamps and has focused regressions. All superseded source/receipts remain
visible; no correction used future verification outcomes.
