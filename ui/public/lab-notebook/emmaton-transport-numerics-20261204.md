# Separating Emmaton transport numerics from shared model error

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/emmaton-transport-numerics-20261204.html) · Delta: transport implementation and observation operators · 2026-12-04 · completed

Completed numerical and output-operator diagnostic: endpoint sampling accounts for much of the apparent extra Emmaton error against QUAL. Smaller timesteps do not solve it; finer cells give mixed historical gains at substantially higher cost. No production state, source or sampler changed.

## Question

How much of our additional Emmaton amplitude and centered error is numerical resolution or endpoint sampling, and does a fixed refinement improve the whole matched station panel?

## Method

Froze four cases before new outcomes: 200 m cells with Courant limits 0.9, 0.45, 0.225, and 100 m cells with 0.9; unchanged archived HYDRO, dispersion law, concentration inputs and full Aug 4–Dec 1 history.

Required exact full-history baseline parity and identical clocks/observation masks for all cases, eight stations and four reused 14-day windows. Recorded ordinary sampling and diagnostic adjacent end-cell averages separately, without changing state.

Verified primary QUAL v8.5.1 source semantics, independent Gaussian reversal/uniform/linear controls, every interval and weekly inventory ledger, positivity and substep limits.

After the first raw inventory gate failed, froze an explicit independently reviewed water-imbalance/floor accounting amendment. Retained raw failures and unchanged unexplained and weekly thresholds; a deliberately unrecorded inventory change still fails.

## Measured

42,455 shared station/time samples, 446 accepted station-days, all station/event/day/regime harms, daily MAE, bias, raw and centered RMSE, fixed tidal amplitudes/phases and numerical differences.

137,088 transport intervals across four histories; raw and explained inventory residuals, full remaining inventory, substeps, analytic errors and actual compute resources.

## Results

Baseline exactly reproduced 11,424 previous full-history samples. Emmaton centered RMSE for the four windows was 887.7/1087.8/1219.8/717.3 µS/cm at the ordinary node, 741.7/897.6/1000.3/612.9 at the adjacent 200 m cell, and 762.4/919.5/1021.2/628.6 for raw QUAL. The end-cell panel removes the apparent excess versus QUAL in this metric but is not identical parcel or observation truth.

The end-cell diagnostic still oscillates 1.79–2.25 times observed amplitude and peaks 1.46–2.14 hours early. Finer 100 m end-cell results approach QUAL; shared physical/forcing/representation error remains.

The 100 m ordinary-output case improves 25 of 32 station/window daily MAEs and worsens 7; it improves 351 of 446 station-days and worsens 95. Aggregate storm MAE worsens 526.89→527.17 µS/cm. Collinsville, Emmaton and storm Antioch/Jersey Point harms remain visible.

Both smaller-timestep cases improve only 8 of 32 station/window daily MAEs and worsen 24. Every tested refinement worsens Emmaton centered error under both operators. More computation is not a reliable reality improvement here.

Analytic zero-dispersion reversal volume-mean error falls 0.002726→0.000597 with 100 m cells, while smaller Courant limits worsen it. Uniform concentration is exact; the simple one/ten-channel advection control agrees to roundoff. These controls do not establish arbitrary junction or cross-junction dispersion accuracy.

All four histories retain one raw interval gate failure. Maximum unexplained normalized interval residual is below 9.88e-13, weekly raw residual below 2.67e-9, maximum imposed junction water imbalance 0.001658 m³/s and actual floor contributions zero. This accounts for a prescribed-water defect; it does not make raw conservation exact.

Replay CPU seconds: 75.4 baseline, 143.9 half Courant, 274.3 quarter Courant, 421.7 finer cells (5.6 times baseline). Successful batch wall time 8 minutes 26 seconds; largest scientific-unit memory peak about 629 MiB. Worker and GEFS collection were verified active after completion.

Independent audit: 571,520 scalar checks, 320 station/branch panels, 4,460 daily branch rows, 270 harmonic fits, 137,088 intervals and zero discrepancies. Failed raw-gate attempt e1 and shell-only e2/e3 attempts remain archived.

## Physics

Explicit accounting identifies small imposed archived-water imbalances without injecting a balancing source. Finer cells improve the analytic tracer controls. Channel-end parcel, cell average and mixed-junction output are distinct quantities; the new panel changes how we interpret earlier comparisons, not the conserved physical state.

## Prediction

No independent forecast gain is established. All four windows were previously examined and use known archived forcing, revised observations and old depth-averaged geometry. The original Port Chicago observation support is retained; Martinez filtering is a separate experiment.

## Decision

Do not adopt costly whole-network refinement as an Emmaton fix. Define and validate an explicit station observation operator before changing publication, assimilation or gate-control callers; then address the excessive and early salinity oscillation shared with QUAL. Preserve the analytic spatial benefit and every field regression.

## Limitations

Old depth-averaged geometry, known future forcing, revised observations and reused events; no 14-day forecast or independence claim.

End-cell average is neither exact channel-end point concentration nor the identical moving QUAL parcel. The normal sampler also serves assimilation and gate controls; no global replacement was made.

Two spatial resolutions establish sensitivity, not asymptotic convergence. Smaller internal steps do not recover unresolved 300-second forcing. EC-volume is a conductivity proxy, not kilograms of salt.

Raw prescribed-water imbalance remains visible. The diagnostic rejects flooded-basin networks; this experiment does not validate flooded-cell or coupled land-water conservation.

Each scientific unit was capped at one CPU and 8 GiB; three refinements ran in parallel after baseline gates. No zero-swap cap was imposed; sampled swap use was zero.

## Reproduction

Original plan SHA-256 6239097909961963501a25cb3a64f0369e3079f3c53f0e4d74505b62131a3530; accounting/resource amendment SHA-256 00664044063277e9390c30b24a818cd629e72cc5b62f30f1553af649b323ad46.

Reviewed source archive SHA-256 8a711740ecbc55880def1bd613f218c301de28fe721a84bae3681a67949b7d7f, based on b0f8f653 plus the recorded research additions; full result SHA-256 972996b3c2e5e13fc5e87d06b5784d27177e467b04da1b2dd725e09f820721f1.

Full arrays/declaration/results: compute /srv/fdmr-compute/research/salinity-qc-emmaton-20261204e/emmaton-e4/results; local outputs/salinity-qc-emmaton-e/emmaton-e4/results. Exact source, runtime and input hashes plus execution/failure receipts are in evidence/execution.json.

Nine focused tests passed on local and compute environments. Independent reproduction: python independent-audit.py RESULTS --reference PRIOR_MATCHED_ARRAYS.

Public scoring evidence is split into replay-core.tar.gz and four per-branch trace archives, each below 3.8 MB. Extract all five into one empty directory, then run: python independent-audit.py results --reference prior-matched. Combined extraction preserved all 57 artifact hashes and reproduced 571,520 checks with zero discrepancies; the large HYDRO/DSS forcing is separately identified by hashes.

## Record history

- 2026-12-04 · Opened before new numerical diagnostics. Previous matched Emmaton errors are already known; detailed alternatives are not yet frozen.
- 2026-12-04 · Fixed numerical cases, analytic controls and separate endpoint-operator panels frozen before new replay outcomes. Confirmed actual output, assimilation and gate-control callers; no core sampler change.
- 2026-12-04 · Preserved first failed raw interval gate and independently reconstructed its input-water contribution. Added explicit accounting amendment before field scoring; scientific alternatives and numerical tolerances remain unchanged. Separate resource amendment permits three refinements in parallel after baseline parity.
- 2026-12-04 · Completed all four histories and fixed scores after reviewed accounting amendment. Preserved shell-only failed attempts. Independent audit found zero discrepancies; no production setting, deployment or push.
- 2026-12-04 · Packaging-only revision: split the 16.6 MB download into five natural archives below the existing 8 MB website asset limit; retained original archive outside repo and verified identical combined evidence and audit outcome. No scientific change.
- 2026-12-05 · Reviewed explicit physics, prediction and decision badges during the publication audit. Removed automatic keyword inference, which could mistake negated gains or retention of a control for candidate success. Original measurements, result prose and evidence are unchanged.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/emmaton-transport-numerics-20261204.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/emmaton-transport-numerics-20261204.json)
