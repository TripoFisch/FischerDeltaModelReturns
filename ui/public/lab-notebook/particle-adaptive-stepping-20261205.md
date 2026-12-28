# Adaptive stepping: better short endpoints, costly and unvalidated long trajectories

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/particle-adaptive-stepping-20261205.html) · Bay and coastal interfaces · 2026-12-05 · completed

Local deterministic refinement improves three pooled short restart endpoints against numerical references. It is not uniformly better along the paths, and a fixed 7.5-second comparator is closer to the 3.75-second reference. Eighteen 14-day cloud runs conserve all mass but establish no observed spill improvement; adaptive runs cost about 19–23 times the legacy CPU. Production retains its 60-second default.

## Question

Can local advection refinement reduce particle integration sensitivity while preserving the clocks and stochastic rules for diffusion, storage and coupled exchanges?

## Method

Freeze two local budgets, 1 cm and 1 mm per 60 seconds, before scoring. Compare one midpoint step with two half steps, divide their endpoint difference by three, and accept the two-half result when within the interval-scaled budget. Split at published field-time knots. This is a local error estimate, not a bound on complete trajectories.

Restrict the opt-in path to forward, nonfloating, mean-view dye. Keep the 60-second outer clock, original diffusivity and one original random increment, storage/weathering/visit updates and 300-second exchange. Preserve the quadratic-time transport bubble and exact native restart coordinates. Explicitly fall back on physical boundaries, unsupported fields, dry crossed cells or controller exhaustion.

Run 15 six-hour restarts at 48, 72 and 120 hours: legacy 60, 15 and fresh 3.75 seconds plus both adaptive policies. Compare against fresh 3.75-second and retained 7.5-second numerical references. Preserve manufactured analytic tests, failed build/test attempts and native compiled/source identities.

After the declared tighter-policy admission test passes, freeze and run 18 full 336-hour clouds: Richmond and Chipps, the same three original seeds, 4,096 parcels and legacy/1-cm/1-mm policies. First require six fresh legacy controls to reproduce all earlier hourly outputs exactly. The fixed inputs and original phase-zero releases are reused development cases.

Retain every hourly mass and regional-inventory ledger, adaptive attempt/fallback denominator, CPU and memory receipt. Recompute the short-window arithmetic independently and reproduce all published scores from archived native records. Historical fixed-step context requires exact forcing hashes and case specifications; it is not counted as another experiment.

## Measured

Absolute Cartesian endpoint distances to both numerical references at each restart hour; pooled six-hour endpoint RMS and intermediate regressions.

All 6,048 cloud mass ledgers, exact legacy parity, current regional inventories, Gate exit/return measures, complete moments and quantiles, controller fallback counts and per-case CPU/RSS.

Manufactured strain, rotation, field-gradient changes, time knots, quadratic transport, late births, wet/finite support and unchanged random/storage behavior.

## Results

All 109 compute tests and strict Clippy pass in the accepted frozen snapshot. Manufactured errors fall from 3.5327 m to 0.000980 m for strain, 1.7096 m to 0.000419 m for rotation, 6.1927 m to 0.000657 m at a gradient change, 10 m to zero at a time knot and 20 m to 0.000305 m for quadratic transport. These are controlled numerical checks.

All 90 restart ledgers close, and all 36 fresh legacy 60/15-second hourly coordinates reproduce their previous continuations exactly. Pooled endpoint RMS against fresh 3.75 seconds changes from 1.902552 m (legacy 60) to 0.290595 m (1 cm) and 0.120250 m (1 mm). Against retained 7.5 seconds the values are 1.899519, 0.261814 and 0.089718 m.

Each adaptive policy is worse than legacy 60 at four of 18 intermediate checkpoints against either reference. Fixed 15 seconds has endpoint RMS 0.322822 m against 3.75 seconds and beats the tighter policy in two of the three windows. The stronger retained fixed 7.5-second comparator has RMS 0.040133 m, better than the adaptive policies. This post-outcome descriptive comparison does not replace the frozen admission rule.

All 18 clouds finish with zero mass error, all 6,048 ledgers pass, and the six controls exactly match 2,016 original hourly rows. No controller exhausts its limits. These checks establish accounting and reproducibility, not environmental accuracy.

Richmond three-seed-mean outside-Gate inventory MAE versus legacy is 0.233266 percentage points for 1 cm and 0.168840 for 1 mm. Between the tolerances it is 0.179666 points, with a maximum hourly difference of 1.318359 points. Relative to retained fixed 15 seconds, the corresponding MAEs are 0.245231 (legacy), 0.120278 (1 cm) and 0.181652 (1 mm): refinement is not monotonically better.

Chipps outside-Gate MAEs versus legacy are only 0.000654 and 0.000727 percentage points, but its largest three-seed-mean outside inventory is only 0.040690% and no parcel reaches the coastal mesh. That weak export signal cannot validate flushing. Tolerance-to-tolerance current-inventory MAEs reach 0.299314 points in San Pablo and 0.352187 in Suisun/Carquinez.

Boundary fallbacks remain explicit: about 0.194% of Bay attempts for Richmond, 1.95–1.98% for Chipps and 7.61–7.96% of Richmond coastal attempts. Dry, missing-field and exhausted fallbacks are zero on these inputs, not proven impossible generally.

Mean paired CPU ratios for 1 cm and 1 mm are 19.168 and 22.250 at Richmond, and 18.922 and 23.387 at Chipps. Public reproduction verifies 735 raw files, nine native source manifests and 24,021 scalar comparisons, including 12 reused fixed-step context cases with 105 identical forcing hashes. No new observation-based skill score is produced.

## Physics

Analytic and restart tests demonstrate improved local deterministic integration within the supported scope. The same outer stochastic/storage approximations, physical boundaries and source-current errors remain. Exact mass closure and local tolerances do not prove converged long paths or correct environmental transport.

## Prediction

No observed spill or new independent event is scored. Numerical references are not truth, seed variation is not weather/operations uncertainty, and more export is not intrinsically more accurate. This study establishes neither operational 14-day forecast skill nor a calibrated probability of coastal return.

## Decision

Retain the opt-in research capability and full negative context; leave the production default at legacy 60 seconds. Audit repeated sampling costs without changing arithmetic, tolerances or physical decisions. Keep optimization parity evidence separate from this frozen science experiment, and require matched observations before claiming predictive improvement.

## Limitations

Only three reused short restart windows and two reused point releases at one phase were tested. Whole-trajectory coupling can diverge when changed positions alter later stochastic branches.

Adaptive deterministic motion still finishes with the existing combined advection/diffusion walk. Physical boundaries trigger fallback; these tests do not validate coastal circulation, shoreline residence or offshore re-entry.

The fixed-step references retain their own errors. Smaller local tolerance does not guarantee closer cloud statistics or environmental truth. Full-cloud historical fixed-step timings are descriptive context, not a fresh controlled CPU benchmark.

The public package reproduces arithmetic and source identity from recorded native outputs. A new native execution additionally requires the separately hashed forcing retained on compute; the compact website archives do not contain all forcing.

## Reproduction

Download the public manifest and each listed file into tools/validation/particle_adaptive_step using its manifest-relative path; preserve the evidence/ subdirectory. Website code and Markdown downloads add .txt: restore their original .py and .md names. Every archive is below 8,000,000 bytes.

With Python 3.12+, run python tools/validation/particle_adaptive_step/reproduce.py NEW_DIRECTORY. It verifies archived members, compiled identities, exact control parity, restart comparisons and cloud scores. The original failed attempts remain archived.

The five-arm endpoint figure can be recreated with the separately linked transport_review_plots.py, --restart-audit evidence/independent-restart-audit.json and --output-dir figures, using NumPy and Matplotlib.

Consult README.md, both frozen plans, the raw manifest and resource receipts for exact policies, declared gates, limitations and original compute paths. Audit optimizations after this experiment must not rewrite these frozen sources or measurements.

## Record history

- 2026-12-05 · Completed manufactured tests, 15 short restarts and the conditional 18-cloud stage on bounded compute. Independently reproduced all public arithmetic. Both plans and failed attempts are retained; default stepping and production fields are unchanged.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/particle-adaptive-stepping-20261205.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/particle-adaptive-stepping-20261205.json)
