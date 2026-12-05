# Continuous runoff state and observed operations closure

This study separates two questions: whether our research water stores conserve
water continuously, and whether actual observed reservoir/irrigation budgets can
be closed. A conservative numerical kernel cannot supply missing operator records.

The fixed [plan](plan.json) carries representative-soil drainage and its existing
generic daily recession coefficient, 0.95, across January–February and the two
November Stage IV windows. One case initializes groundwater once at the first
evaluation origin from supported pre-origin flow; the other starts with zero
groundwater at the weather initialization origin. The first case has no claimed
groundwater budget before that initialization. Neither case resets between events,
adds a second constant base flow, fits a coefficient, or applies an invented
reservoir correction. All six earlier windows and four original comparators remain
in the report; the incompatible November MRMS histories are not joined.

Hourly comparisons retain the original exact quality masks. Daily comparisons
require all 24 matched hours on the weather-day clock. Full continuous model water
budgets include hours without gauge coverage and hours between scored events;
covered observational volume remains separate. Daily weather still cannot establish
subdaily storm timing, and these previously scored, revised-weather experiments
are not independent forecast validation.

## Results

The [actual compute results](results/primary.json) and
[independent metric reconstruction](results/analysis.json) retain every case.
All 36 original prediction/observation/time arrays are pointwise identical to the
earlier artifact. The two first-origin predictions exactly reproduce their prior
first-event return case. Every modeled continuous ledger closes within
4.55e-13 mm, including carried routing storage and the explicitly unresolved
unknown-area sink.

Hourly RMSE in m³/s, on identical supported hours:

| Window | Hours | Earlier static soil | Earlier independent return | Continuous first-origin return | Zero-G from weather start |
|---|---:|---:|---:|---:|---:|
| January |743/744|10.87|13.12|13.12|27.09|
| February |672/672|16.52|13.83|14.61|16.11|
| November 18 Stage IV |73/120|13.40|30.01|30.01|39.65|
| November 29 Stage IV |91/91|0.65|3.37|16.19|22.32|

At February 1 the carried groundwater store is 14.7371 mm, versus 2.6016 mm in the
earlier independently initialized February experiment. Joining those independent
windows as if they were one continuous run would remove **10.2290 million m³** of
modeled water. The earlier study explicitly described independent initialization;
this is not evidence of a production state-reset defect. Carrying that water
increases February RMSE 5.64% and its volume from 37.20 to 45.00 million m³ against
29.52 million m³ observed (+52.4%). Of that initial-state difference, 7.7963 million m³
returns during February and 2.4327 million m³ remains in storage at March 1.

![Observed flow, model comparisons and continuous versus independent groundwater storage](continuous-storage.png)

Continuous November performance also deteriorates. Unlike the January–February
comparison, the November second-window soil/rain initialization differs too, so
its change cannot be attributed to groundwater alone. November persistence remains
much stronger. Strict daily cohorts contain 30 January days, 28 February days, and
only 2/3 November days; they agree with the main negative conclusion but cannot
validate peaks in the missing hours. Only February has identified complete-window
peak/recession timing, still subject to the daily-weather timing limitation.

Retain continuous conservative accounting as a research component. **Do not
promote the all-return assumption or these generic groundwater settings.** Better
bookkeeping exposes excessive delayed return; it does not resolve reservoir
operations, soil-to-stream connectivity, or channel losses. All 18 observational
control-volume ledgers remain open because necessary storage and transfer records
were not obtained. The [source audit](../runoff_operations/closure_sources/README.md)
and its operator data request identify what is still needed.

## Operations topology and input contract

The [directed ledger](ledger.py) audits the lake, the creek, and an expanded network.
An internal transfer cancels when both endpoints are inside the control volume.
Unknown external terms and missing endpoint storage prevent a complete observed
residual; a partial known-term sum is explicitly not a budget residual.

This is a lake/main/fish-farm/creek **network**, not the whole geographical
watershed. Net irrigation delivery exits the network even when the fields remain
inside the catchment. Field storage and ET are outside this control volume; any
return must be measured as a separate crossing. Possible emergency lake-to-Kreth
supply, main-line leakage, and creek precipitation/evaporation are explicit terms,
unknown unless supported or independently established negligible.

The [expanded topology audit](results/topology-audit.json) adds those four possible
boundary terms after the original replay. It uses the same frozen observations
and does not change any known volume, model trajectory or score. The original
compute result remains byte-exact; all 18 observational ledgers remain unresolved.

The JVID 2025 primary report distinguishes the **total 36-inch main withdrawal** from
**net irrigation delivery after the Resort fish-farm branch**. The Resort branch
returns water to the creek; the Caviar farm has a separate lake outlet. Counting
the total main and Resort branch as two reservoir withdrawals would double-count
water. Each main record therefore requires a documented meter scope. Total weir
already includes generators and the cone valve: use the total or every constituent,
never both. Historical fish-flow ranges, irrigation-season policy and overlapping
water-right claims do not supply measured 2026 event boundaries.

An operations input contains `periods`, each with `name`, `start`, `end`, `transfers`
and `storage`. Transfer keys are `ledger.EDGES`; their volumes must specify `value`,
`unit: "m3"`, exact `start`/`end`, `complete: true`, accepted observation status and
`source`. Storage keys are `ledger.NODES`, with `initial` and `final` observations
at the exact endpoint timestamp. Missing or flagged values stay unknown. Explicit
zero requires its source/physical reason. A main record additionally needs
`meter_scope: "upstream_of_resort_branch"` or
`"net_delivery_after_resort_branch"` as appropriate.

Until complete operations and an independently matched upstream-basin inflow or
spatial runoff partition exist, the continuous predictions remain structural
natural-hydrology scenarios. The dam-basin area fraction is not a discharge
fraction. The unsupported-soil area's CN retention/loss remains a named unresolved
sink, so algebraic model closure is not physical closure of the whole watershed.

## Reproduction

Use the frozen previous [prepared data](../runoff_drainage/results/inputs.json.gz)
and old code/results unchanged:

```sh
python tools/validation/runoff_closure/prepare_operations.py \
  tools/validation/runoff_drainage/results/inputs.json.gz operations.json
python tools/validation/runoff_closure/run.py \
  tools/validation/runoff_drainage/results/inputs.json.gz \
  tools/validation/runoff_closure/plan.json operations.json new-results-directory
```

The runner asserts original baseline score/mask parity, stores trajectories in
`trajectories.npz`, and records source/code hashes in `results.json`. The plan was
frozen before these new continuous-state scores; the earlier event outcomes were
already known. Changes to physical configuration require a new declared study.

The [receipt](results/receipt.json) records the frozen input archive, actual compute
unit and resource accounting. The 1 CPU/8 GiB run completed in 1.35 CPU seconds. Its
requested `RuntimeMaxSec` was ineffective with systemd `Type=oneshot`; no effective
wall-time limit is claimed. Future oneshot runs must use `TimeoutStartSec`.
