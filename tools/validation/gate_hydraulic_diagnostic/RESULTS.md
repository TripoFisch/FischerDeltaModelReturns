# Hydraulic timing diagnosis

The retained 125 m / 30 s oscillation is consistent with amplification caused
by repeating unequal native steps. This is a synthetic numerical diagnosis,
separate from the scalar reconstruction candidate and from observed Gate skill.
All seven frozen cases completed. The unchanged baseline reproduced every
retained scientific endpoint through 89,424 s bitwise.

## Same-time comparisons

Every value below uses the identical 201 timestamps, 0–12,000 s inclusive at
60 s intervals, against the retained 7.5 s numerical reference. The reference
is a model calculation, not truth. Geometry, closures and initial state are
unchanged; `equal` changes only how native steps partition an exchange interval.

| Case | Velocity RMS error (m/s) | Maximum velocity error (m/s) | Surface RMS error (m) | Internal-interface RMS error (m) |
| --- | ---: | ---: | ---: | ---: |
| Coupled, 30 s | 0.0340027 | 0.135937 | 0.0847030 | 0.124589 |
| Coupled, 60 s | 0.000234981 | 0.000716729 | 0.000161546 | 0.0000897963 |
| Coupled, 15 s | 0.0000152073 | 0.0000525359 | 0.0000117234 | 0.00000643738 |
| Coupled, 30 s, half CFL | 0.0000475157 | 0.000217435 | 0.0000839317 | 0.0000459004 |
| Coupled, 30 s, equal | 0.0000589166 | 0.000190855 | 0.0000427163 | 0.0000236423 |
| Prescribed boundaries, 30 s | 0.0333361 | 0.129452 | 0.0816446 | 0.125586 |
| Prescribed boundaries, 30 s, equal | 0.0000234133 | 0.000111654 | 0.0000376323 | 0.0000216262 |

Prescribed boundaries use the same fixed fine-run basin states at exact 30 s
endpoints. They do not respond to the diagnostic Gate. The oscillation persists
under those boundaries, so finite-column iteration is not necessary for it.
Equal partition suppresses the anomaly in both configurations on this support.
It does not establish a general stability guarantee or justify changing defaults.

## Prediction and observed growth

Before the new coupled outcomes, the homogeneous, frictionless, fixed-boundary
linear pressure/continuity calculation predicted mode 27 of 32, cycle radius
1.059157668 per 30 s, and growth 0.001915798/s. Using the actual first native
step sequence gives 1.059131082 and 0.001914961/s. Equal partition gives unit
radius to rounding. The observed nonlinear growth is smaller: approximately
0.00126/s before saturation. The simplified prediction omits friction,
advection, changing depth and responsive boundary feedback; the numerical
agreement is in the unstable mode and mechanism, not an exact growth rate.

| Fixed window (s) | Coupled mode-27 log growth (/s) | Prescribed mode-27 log growth (/s) |
| --- | ---: | ---: |
| 0–1,200 | Undefined: initial error is zero | Undefined: initial error is zero |
| 1,200–3,600 | 0.00125813 | 0.00125499 |
| 3,600–6,000 | 0.00125747 | 0.00125765 |
| 6,000–8,400 | 0.00122295 | 0.00122249 |
| 8,400–12,000 | 0.0000634617 | 0.0000543319 |

Mode 27 is the largest error mode at all five nonzero fixed window endpoints
in both baseline 30 s cases. All 32 modes, every common timestamp, all controls
and every fixed window remain in `modal-b.json`. The late decrease in growth
is retained. The separate shortened terminal interval is not used to select
the common support or explain the earlier onset.

## Native identities and independent control

Across the seven traces, the maximum momentum-equation residual is
9.03e-17 m/s, water-update residual 9.10e-13 m², and homogeneous-pressure
residual 2.87e-15 m/s². No face-layer water flux was limited. Native integrated
port budgets have maximum absolute residuals below 3.42e-8 m³ water,
1.31e-6 psu·m³ salt, and 5.74e-14 kg dye. These checks verify the exposed
algebra and accounting; conservation alone does not establish stable dynamics.

The independent prescribed-carrier, neutral-interface test produces amplitude
ratio 1.0036931963349554 versus its centered discrete prediction
1.0036931963096714. Its maximum thickness residual is 3.95e-14 m. Continuum
amplitude is constant. Thus centered layer-water transport has the predicted
small 0.3693% amplification and phase error, but this control does not explain
the large coupled gravity-mode oscillation by itself.

Unmodified baseline and instrumented-default binaries match all state and port
arrays over 600 s. The trace-enabled/default checks also match bitwise. There
were 128 passing Rust tests, three passing independent scorer tests, and the
separate isolated export. The seven-case batch used 227.62 CPU seconds and
670,363,648 peak resident-accounted bytes under its 2 CPU / 6 GiB / zero-swap,
30-minute limit. A preceding launcher failed because `/usr/bin/time` was
unavailable, before any simulation; its script and log are retained.

## Broader controls and failures

The second plan was approved and corrected for periodic Fourier aliasing before
new outcomes: its unique resolved modes are 3, 11 and 15 on 32 periodic cells.
These differ from the first experiment's fixed-boundary mode 27. The plan
retains nine standalone configurations under both schedules, three fine
references, two new coupled configurations under baseline/equal/fine settings,
and the exposed full-duration equal continuation. All 28 runs completed. All
21 standalone inventory, positivity and CFL checks pass; all seven coupled
raw-budget audits pass. These are completion/accounting results, not a claim
that every physical or stability control passes.

| Same-clock numerical comparison | Baseline velocity RMS error (m/s) | Equal velocity RMS error (m/s) |
| --- | ---: | ---: |
| Exposed original case, full 89,424 s | 0.0556225 | 0.000329123 |
| New shallow coupled case | 0.000329121 | 0.000322744 |
| New stronger-tide coupled case | 0.000424415 | 0.000410641 |
| Wave over varying depth | 0.193570 | 0.0787409 |
| Wet/dry release | 0.172946 | 0.123170 |
| Reversing level ports | 0.0274309 | 0.0256922 |

Each row uses its own exact shared clocks and the declared numerical reference;
rows are not pooled. Wet-support disagreements with the fine release reference
decrease from 16 to 10. That is an error reduction, not an exact wet-front
solution. Fine-reference comparisons also retain every maximum and all scalar
inventories in the machine-readable receipts.

Equal partition still has substantial dispersion and bounded amplitude error.
The periodic mode-15, 53 s case reaches 2.69 times its initial modal amplitude,
and the high-frequency phase errors approach π over the long run. Reducing an
unstable amplification does not make this first-order hydraulic scheme accurate.

More decisively, before the held-out runs, the repeated exchange sequence
17/37/53/11 s predicted an equal-schedule mode-15 cycle radius of 1.079056742
over 118 s, or 0.000644807/s growth. The unchanged native mode-11 initial case
develops a small mode-15 disturbance. Its surface/velocity modal amplitude
grows from 4.35e-11 m at 3,540 s to 9.33e-9 m at 11,800 s, approximately
0.000650/s. All modal samples remain available; no extra mode-15 native case
was selected after that prediction. The effect is small in this run but blocks
a general variable-clock stability claim.

The baseline stratified lake over uneven bed fails still-water preservation:
maximum velocity reaches 2.066 m/s and maximum level/interface change 5.577 m.
Equal partition passes the declared still-water thresholds in that case. The
baseline's untrimmed maximum dye-concentration error is retained. A separately
labeled post hoc inspection locates it in 4.44e-13 m³ of water, only
7.11e-18 m thick, with a 3.02e-19 kg inventory discrepancy. Across the entire
run the maximum deviation from `dye = concentration × volume` is 7.55e-15 kg;
layers at least the solver's 0.01 m wet threshold preserve concentration within
3.01e-20 kg/m³. This explains conditioning at vanishing volume; it does not
remove the failed lake or change the frozen untrimmed score.

The held-out batch passed strict math/Python Clippy, used 75.82 CPU seconds and
243,634,176 peak accounted bytes, and retained the same resource limits. Five
independent scorer tests pass. Full-source, plan, failure and resource hashes
are retained with all raw states and native clocks.

## Decision

Keep equal partition as a feature-gated research diagnostic with unchanged
production defaults. A next pressure/continuity integrator needs a shared
linear-energy or equivalent variable-step stability property; individually
CFL-safe steps are insufficient. No field calibration, real-world current
skill, spill forecast skill, or new Bay/coast physics is claimed.
