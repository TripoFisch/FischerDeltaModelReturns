# Native midpoint outcome handoff

Observed 2026-12-06 at 13:48 UTC. Research only; defaults remain unchanged.

## Completion and admission

The frozen queue completed 105 pure trial comparisons, 21 adaptive graph simulations, 12 closed native mode runs and 16 finite-owner dye runs. All pure trials passed. The independent block auditor passed **28/28** mode/dye cases with no missing cases or refusals. It reconstructed the mode references, state/error/energy fields, per-owner/channel/global water-salt-dye budgets, candidate face/port accounting, constant concentration, and fixed clocks/controller budgets. All 8 method pairs, 20 primary grid/time sensitivity pairs, 2 zero-dye diagnostics and 6 mode pairs remain in the receipt.

The adaptive graph cohort is **not fully admitted: 20/21 audits passed**. `finite-columns` (`case-3640fc17a9bf91f3--adaptive`) completed 12,000 s but failed the existing energy/work gate: maximum residual **2.7314133177469557e-9** in energy divided by density units. Its maximum weighted state error was 0.01597797189, backward residual 9.998282854e-14, with 82,984 accepted half steps. All its other checks passed. This is an invariant-tolerance miss in retained numerical evidence, not a missing-output or harness exception. Its cumulative cause still needs diagnosis; no tolerance or source was changed after seeing it. The pure-adaptive command correctly exited nonzero.

## Closed native mode results

Independent cosine-chain reconstruction confirms the following maximum weighted state errors over 600 s. Values are fractions of the fixed initial physical norm.

| dx (m) | Exchange (s) | Default | Midpoint | Midpoint maximum relative energy drift |
|---:|---:|---:|---:|---:|
| 500 | 30 | 1.26914178 | 0.01563630 | 9.893e-10 |
| 500 | 60 | 1.13772168 | 0.01589090 | 3.53e-10 |
| 250 | 30 | 1.91445532 | 0.01602914 | 4.142e-10 |
| 250 | 60 | 1.72286450 | 0.01613554 | 4.485e-10 |
| 125 | 30 | 2.00382723 | 0.01615325 | 6.943e-10 |
| 125 | 60 | 1.96270075 | 0.01619143 | 1.4e-09 |

Candidate errors are 1.56–1.62%, compared with default 113.77–200.38%; candidate maximum relative energy drift is at most 1.401e-9, compared with default 0.173–0.504. This demonstrates a benefit for the declared homogeneous fixed-coefficient mode test. The default retains nonlinear terms, so this is not an isolated time-integrator comparison, a stratified-current validation, or an observation-based skill result. The subsecond mode timings are not a rigorous runtime benchmark.

## Finite-owner dye results

All 16 cases completed their declared durations, including still, zero-dye and constant-concentration controls for each method. No negative inventory, reciprocal budget, external-forcing, constant-concentration or controller-budget failure was found. The maximum per-exchange closure residuals across the channel, either finite owner and whole system were:

- Water: 1.1337397154e-6 m³.
- Salt: 3.5185366869e-5 psu m³.
- Dye: 2.5242030688e-12 kg.

These are actual residuals, each admitted against the frozen scale-aware tolerance. Both zero-dye comparisons had exactly equal retained hydraulic arrays and iteration counts to their corresponding 100 kg runs; this observed equality is stronger than the predeclared coupled diagnostic requirement. Candidate trial counts remained within their fixed horizon budgets.

Final channel dye from the 100 kg release remains strongly grid dependent; midpoint does not resolve the donor-cell transport spreading demonstrated previously.

| dx (m) | Exchange (s) | Default channel dye (kg) | Midpoint channel dye (kg) | Signed midpoint minus default (kg) |
|---:|---:|---:|---:|---:|
| 500 | 120 | 71.05749378 | 71.03864063 | -0.01885316 |
| 500 | 60 | 71.01038104 | 70.99113804 | -0.01924300 |
| 500 | 30 | 71.00057841 | 70.98081366 | -0.01976475 |
| 250 | 60 | 87.24453662 | 87.23370064 | -0.01083598 |
| 125 | 60 | 96.63306491 | 96.62791014 | -0.00515477 |

Every signed owner/port sensitivity is retained in the audit, separately by quantity and units. More export or less retained dye is not an accuracy gain without an exact transport reference; gross recrossings are not unique parcels. No realistic Gate vertical-profile improvement is established by this one-layer pressure-only experiment.

## Durable evidence and next gate

Remote research root: `/srv/fdmr-compute/research/gate-native-midpoint-20261206b`. Exact compiled source is `source-c`; binary SHA256 `3362e8c4f28c03f3f4c638a399c29a98f4005318fe77b519cd7457feb3323ce7`. Raw native blocks, adaptive prefixes and all queue return codes are preserved there.

Exact receipts are committed under `tools/validation/gate_native_midpoint/evidence/desktop-handoff/`: `block-independent-audit.json`, `pure-adaptive-results.json`, and `experiment-queue.json`. The block audit SHA256 is `d14c667ca0d3493ecf1e7817e54874ca4455ba35e013cd38dfebce9c4b2dcf3a`; its auditor SHA256 is `8ee16510bbf9ba79ecba38b61d509643055209448d4ff9518d16465d6dbf1265`.

Next: independently isolate the finite-columns energy/work miss using retained state and trial ledgers before proposing any solver/tolerance change. Publish a compact hashed new-evidence package and validate its actual notebook download closure. This handoff is not a deployment or unconditional admission report.
