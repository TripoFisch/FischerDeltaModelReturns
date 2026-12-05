# E3 actual-carrier evaluation interface

This lane evaluates the E3 streamfunction correction. It does not choose its mathematical construction, change production defaults, or launch remote work automatically. Full comparisons require the prototype's physical gates and coordinator approval first.

**Post-outcome diagnostic amendment:** The full E3 audit subsequently failed 35 gradient/tangential-jump points. E3 remains ineligible for promotion. On 5 December at 08:06:46 UTC, the coordinator separately authorized measuring this rejected candidate's currents and dye response. `rejected-diagnostic-amendment.json` records that decision; it is not presented as the original preregistration. The writer's default still refuses the failed candidate. Explicit `--rejected-diagnostic` requires all 1,345 points, no missing/failed coefficients or evaluation errors, every flux and speed gate passing, and the exact source/geometry/coefficient hashes. Original failed gates remain in the receipt, and `promotion_forbidden=true` propagates through native, current and replay results. No later score can erase the physical rejection.

The carrier is the unchanged section-control P1 velocity plus `curl(psi)/H` inside the actual triangle, where `H` is P1 depth plus the same water level. No nodal reprojection is permitted. The correction is applied at runtime to each view. Its exact zero **added** integrated divergence preserves the baseline's existing residual; it does not establish absolute hydrodynamic continuity or impermeable source shore flow.

## Frozen comparison inputs

The prior campaign root is `/srv/fdmr-compute/research/coastal-currents-20261204h` (`HROOT` below).

| Input | Location / identity |
|---|---|
| 337 hourly field knots, 21 November–5 December 2026 | `HROOT/results/fields-h2/series.npz`, SHA256 `300054746441f531f7da0dd9a91b52942b61a6e86055198c83be02df9004b86c` |
| Unchanged control publication | `HROOT/results/fields-h2/branches/control`, including serialized geometry and F32 core day files |
| Coastal geometry | 1,217 nodes, 2,243 triangles, 66 shared Bay edges, 94 outer-open edges, 29 shore edges |
| Original primary radar caches | `/srv/fdmr-compute/research/whole-system-hour-20261204f/bay/input/{coast,bay}/hfradar_ucsdHfrW2.npz` |
| Prior radar pairs/results | `HROOT/results/radar-h2`; same observations, regions and exposed time blocks retained |
| Prior 192-case declaration | `HROOT/specs-h3/receipt.json`; 64 control releases define this campaign's paired cohort |
| Prior control traces | `HROOT/results/reused-controls-h3` |
| Prior E1/raw traces and final summaries | `HROOT/results/replays-h3`, `HROOT/results/replay-scores-h4` |
| Prior native binary | `/srv/fdmr-compute/research/whole-system-hour-20261204f/tracer/binaries/fixed-mc-f7`, SHA256 `29e32c850454c88887987848764e07db661741832764d8fd718675c397a1524c` |

All these dates and cases have been exposed. Old block names containing `held` remain identifiers only; they are not new holdouts. Retrospective forcing and WCOFS radar-assimilation dependence remain limitations.

## Candidate publication contract

The prototype supplies `t`, `psi`, and `bubble` in an NPZ, each streamfunction array shaped `[337,1217]`. `bubble[k] = psi_at_midpoint - (psi[k]+psi[k+1])/2`; the unused final bubble must be zero. These are transport streamfunctions in `m3/s`. Input geometry is exactly the serialized control geometry. A separate prototype receipt records its source, plan, geometry/input hashes and physical gates; the writer archives that receipt without replacing its meaning.

Four optional **F32**, never quantized, nodal fields are appended to the existing coastal core FDF:

`transport_psi_hi`, `transport_psi_lo`, `transport_bubble_hi`, `transport_bubble_lo`.

Each scalar splits as `hi=float32(value)`, `lo=float32(value-float64(hi))`. At interval fraction `a`, the native carrier uses

`psi(t) = (1-a)*psi0 + a*psi1 + 4*a*(1-a)*bubble_left`.

Core `u`, `v`, levels, view arrays, geometry, node diffusivity, storage, all Bay/network fields, releases and the absolute end time stay unchanged. Round-trip field equality, exact hourly support, field units/encoding, prototype provenance and a native point-sampler comparison are prerequisites for scoring. The four-hour prototype result alone does not authorize the full run.

## Evaluation stages

1. Audit every knot and interval fractions 0.25, 0.5 and 0.75. Compare exact donor/receiver edge product integrals, added cell and shore residuals, absolute residuals including storage separately, and global budgets. Inspect within-edge normal traces and adjacent-triangle tangential jumps; interior gradient alone can miss a discontinuous RT0 field. Evaluate actual serialized fields, not just solver arrays.
2. Probe the new native `velocity_in_triangle` carrier against the independently evaluated point field at all triangle centroids and each triangle's own vertices, including surface and bed views. Fixed 17 knot/quarter times give 457,572 native queries. Preserve baseline/no-psi behavior. Native manufactured variable-depth and crossing tests belong to the engine lane. The additional 24-case real-geometry refinement keeps the 300s fate-observation clock fixed while advancing internally at 60/30/15s.
3. Score current vectors against the identical radar cohort, raw remapped WCOFS, section control, zero current and an exact prior-day observed repeat. Carrier, top-level and 2m approximations remain separate; radar observes approximately the upper metre. Candidate failure cannot improve scores by deleting rows. Retain all regional/block harms and direction/amplitude/bias metrics.
4. Rerun **64 control + 64 candidate** releases using the same new binary. Do not reuse old control trajectories merely because a new executable should be equivalent. Compare all 41,856 hourly ledgers and every fate curve; old E1/raw results remain historical context. Complete releases use ages 336/330/324/318 hours at the common absolute endpoint, with 72h and 168h panels.

Instantaneous radar comparisons remain primary. Mean-time sensitivities integrate the actual rational point velocity over each hour using eight-point Gauss–Legendre quadrature on each piece separated by a knot. Both centered and preceding-hour conventions are retained on one stricter common mask. Choosing the best time convention from outcomes is prohibited.

Use the shared `fdmr-research-hour.slice`, at most eight research CPU equivalents and 22 GiB aggregate. Every numerical process has one BLAS thread. A replay batch uses at most eight subprocesses and its declared combined memory ceiling. The coordinator owns remote scheduling and approval; no script here deploys or publishes.

## Execution order

The full coefficient producer is `tools.validation.coastal_flux_e3.full_audit`, owned by the mathematical-prototype lane. Its `results.json` must declare all 1,345 physical points eligible and match the exact source, geometry and coefficient hashes. This lane requires the rebuilt native Python binding that writes corrected files as FDF major2; it refuses the older binding's major1 output. It does not manually alter file headers.

For the separately authorized rejected diagnostic only, append `--rejected-diagnostic` to the writer command below. This selects the strict nonpromotable diagnostic contract above; it does not turn `native_candidate_eligible` true. Actual native sampling parity still precedes any current or trajectory comparison. All numerical and observation gates remain unchanged and are reported even when they fail.

With `PYTHONPATH` selecting that binding and the frozen source, the coordinator runs the following stages. Each output directory must be fresh. Placeholders stand for absolute frozen paths, not mutable `current` links.

```sh
python tools/validation/coastal_flux_e3_eval/write_candidate.py --baseline HROOT/results/fields-h2 --candidate FULL/coefficients.npz --prototype-receipt FULL/results.json --out FIELDS
cargo build --release --manifest-path tools/validation/coastal_flux_e3_eval/Cargo.toml --target-dir PROBE_TARGET
python tools/validation/coastal_flux_e3_eval/probe_native.py --fields FIELDS --series HROOT/results/fields-h2/series.npz --binary PROBE_TARGET/release/coastal-e3-sampler-probe --out PROBE
python tools/validation/coastal_flux_e3_eval/prepare_replays.py --prior HROOT/specs-h3/receipt.json --fields FIELDS --binary NEW_NATIVE --out SPECS
python tools/validation/coastal_flux_e3_eval/prepare_convergence.py --specs SPECS --out CONVERGENCE_SPECS
python tools/validation/coastal_flux_e3_eval/run_replays.py --specs CONVERGENCE_SPECS --out CONVERGENCE_RUNS --workers 8
python tools/validation/coastal_flux_e3_eval/score_convergence.py --specs CONVERGENCE_SPECS --runs CONVERGENCE_RUNS --out CONVERGENCE_SCORES
```

After the required physical/native and numerical-resolution gates are reviewed, run all 128 paired cases with `run_replays.py --specs SPECS --out RUNS --workers 8`, then score with `score_replays.py --specs SPECS --runs RUNS --old-controls HROOT/results/reused-controls-h3 --out DYE_SCORES`. Observation scoring uses `score_radar.py --fields FIELDS --series HROOT/results/fields-h2/series.npz --prior-pairs HROOT/results/radar-h2/coast-pairs.npz --comparison-plan tools/validation/coastal_currents/plan.json --native-receipt PROBE/receipt.json --out RADAR_SCORES`.

`operator-amendment.json` fixes the actual-geometry observation operator before outcomes. Original physical observation coordinates stay fixed; all branches use recomputed weights on serialized geometry. Coverage changes and old-control operator differences are retained. `convergence-amendment.json` fixes the engineering numerical/observation screens; the labels B4/B5 do not constitute fresh holdouts. Failed cases and failed gates must remain visible rather than being replaced or tuned away.
