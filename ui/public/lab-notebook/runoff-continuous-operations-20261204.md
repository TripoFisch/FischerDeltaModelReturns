# Continuous storage exposes excess return; observed operations budgets remain open

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/runoff-continuous-operations-20261204.html) · Weather and runoff · 2026-12-04 · completed

Carrying groundwater between months preserves water that separate initializations would discard. This sound accounting change worsens prediction under the all-return assumption, and missing measured operations prevent physical closure of the real lake-creek network.

## Question

What changes when runoff stores carry continuously, and can independently observed reservoir releases, imports, irrigation and returns close the real operations budget?

## Method

Freeze two continuous cases: groundwater initialized once from first-origin flow, and zero groundwater at weather initialization. Carry soil and return stores across January-February and compatible November Stage IV windows.

Preserve all original comparators pointwise and use identical hourly quality masks. Require all 24 matched hours for daily comparisons; keep continuous modeled budgets separate from covered observed volumes.

Audit lake, creek and expanded-network transfers, meter scope, exact period coverage and endpoint storage. Distinguish total main withdrawal from net delivery after a fish-farm branch and avoid counting total weir plus constituent outlets twice.

The continuous plan preceded its new scores, while earlier event outcomes were known. Additional topology terms were audited after the run without changing scores. This notebook is a retrospective write-up.

## Measured

Continuous model water closure, preserved comparator parity, matched discharge metrics, carried initial water, and completeness of observed operations ledgers.

## Results

All 36 original prediction, observation and time arrays remained pointwise identical. Continuous modeled ledgers closed within 4.55e-13 mm, including routing storage and the explicitly unresolved unsupported-area sink.

February starts with 14.7371 mm of carried groundwater versus 2.6016 mm under the earlier separate initialization. Treating the separate runs as continuous would remove 10.2290 million m3 of modeled water; the earlier study had correctly declared its separate initializations.

February RMSE rises from 13.83 to 14.61 m3/s; volume rises from 37.20 to 45.00 million m3 against 29.52 observed. Of the state difference, 7.7963 million m3 returns during February and 2.4327 million m3 remains at March 1.

November first-window RMSE remains 30.01, while the second rises from 3.37 to 16.19 m3/s. Soil/weather initialization also changes in that comparison, so the November difference cannot be attributed to groundwater alone.

All 18 observational control-volume ledgers remain open because required storage and transfer records were not obtained. Historical monthly statistics, policy flow ranges and nominal pump capacities do not replace event records.

The compute replay used approximately 1.35 CPU seconds under one CPU and 8 GiB. Its requested systemd RuntimeMaxSec was ineffective for a oneshot service; no effective wall-time limit is claimed for that historical run.

## Physics

The research replay conserves soil, groundwater and routed water continuously. Its directed operations ledger cancels internal transfers and refuses to label a partial known-term sum as a complete observed budget.

## Prediction

Continuous state increases February RMSE from 13.83 to 14.61 m3/s and November's second-window RMSE from 3.37 to 16.19. Conservation is improved; prediction is not. The return fraction and operations remain unresolved.

## Decision

Keep continuous conservative accounting and the explicit boundary contract, without promoting generic all-return settings. Actual measured storage and transfer records are still needed; no outside requests or invented operational histories are used.

## Limitations

This is a lake/main/fish-farm/creek network budget, not a complete geographical watershed. Field storage and ET are outside it; irrigation delivery exits and any return is a separately measured crossing.

Possible emergency lake-to-Kreth supply, main leakage and creek rain/evaporation remain explicit unknowns. Missing terms never become zero.

All-return is not established soil-to-stream connectivity. The unsupported-soil sink and unavailable managed histories prevent physical closure despite numerical closure.

Reused observed-weather experiments and coarse daily rain do not establish issued forecasts or subdaily timing.

## Reproduction

python tools/validation/runoff_closure/prepare_operations.py tools/validation/runoff_drainage/results/inputs.json.gz operations.json

python tools/validation/runoff_closure/run.py tools/validation/runoff_drainage/results/inputs.json.gz tools/validation/runoff_closure/plan.json operations.json NEW_OUTPUT_DIRECTORY

Frozen input, plan, code and result hashes and compute resource accounting are retained in results/receipt.json; the subsequent topology audit preserves original compute bytes.

## Record history

- 2026-12-04 · Retrospective notebook write-up of the completed continuous-state experiment and later topology audit. Better conservation and worse prediction are recorded separately.
- 2026-12-05 · Reviewed explicit physics, prediction and decision badges during the publication audit. Removed automatic keyword inference, which could mistake negated gains or retention of a control for candidate success. Original measurements, result prose and evidence are unchanged.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/runoff-continuous-operations-20261204.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/runoff-continuous-operations-20261204.json)
