# Missing river forcing: retain state and expose uncertainty

The frozen experiment recovers useful prediction support without demonstrating a new accuracy gain. On the June 17 upper-river window, absolute-storage predictions increase from **931 to 1,344 native observed timestamps** and from **144 to 318 filtered timestamps**. On identical common samples, RMSE is essentially unchanged: **7.01128 to 7.01141 m³/s native**, and **3.54808 to 3.54829 m³/s filtered**. This is a state-handling result, not operational forecast improvement.

The [plan](plan.json) was frozen before candidate scores at 2026-12-05T00:47:15Z, December 4 locally. The previous strict upper screen and all previous experiments remain unchanged. The [full compact receipt](results_summary.json) includes every score, parameter/source closure, numerical ledger, independent audit and execution receipt.

## Raw-source diagnosis

The [raw audit](source_gap_audit.json) verifies retained USGS pagination, identities and hashes, duplicate consistency and native clock alignment. Warm FSB has 68 explicit missing sentinels and 36 absent knots; winter has 56 and 44. Warm Verona has 820 ESTIMATED knots in two long runs and 122 absent knots, while winter Verona is complete. No retained-page omission, conflicting duplicate or off-grid timestamp was found. This classifies provider-record support; it does not establish a physical instrument outage or exclude later provider revisions.

The June 23 FSB event includes 48 missing native knots, or 12 hours. Resetting the entire coupled chain after that late-entering boundary gap discards valid upstream state. Here, each component contributes an observed value or an explicit lower/held/upper forcing scenario at its receiving stage. The original exact coupled integrator carries those three states forward. Its initial complete-state initialization and initial warmup are retained; subsequent gaps do not restart it.

## Controlled omissions: state-memory check

July 25 is reused as a numerical control, not a new field holdout. Full aligned history, score and padding support passed the required gate. Fixed 1-, 6-, 12- and 24-hour Feather-inlet omissions are compared with the unmasked model trajectory. The two cap scenarios use 2 or 4 times the source’s pre-origin 72-hour maximum, with the declared floor and last-known-input safeguard. No cap was selected after scoring.

| Missing interval | Strict available samples | Retained-state samples | Point RMSE against unmasked model, m³/s | Largest interval width: 2× / 4× cap, m³/s | First post-gap width below 1% baseline: 2× / 4×, h |
| --- | ---: | ---: | ---: | ---: | ---: |
| 1 h | 996 | 1344 | 0.01295 | 423.17 / 846.34 | 2.75 / 3.00 |
| 6 h | 976 | 1344 | 0.07669 | 545.42 / 1090.83 | 2.75 / 3.25 |
| 12 h | 952 | 1344 | 0.15771 | 545.44 / 1090.88 | 2.75 / 3.25 |
| 24 h | 904 | 1344 | 0.24710 | 545.44 / 1090.88 | 2.75 / 3.25 |

All eight duration/cap combinations contain the unmasked model trajectory at all 1,344 score samples, with zero withheld-source violations of the assumed bounds. These are four omissions under two assumptions, not eight independent events. The small held-input errors are from this relatively stable July forcing; they do not show that holding a release during a storm is safe. The largest bands are deliberately broad and can be uninformative during a gap.

The old full-chain warmup is about 85.8 hours in this control. A late-stage Feather uncertainty can instead decay on that stage’s shorter time scale while known upstream state continues. The 2.75–3.25 hour recovery numbers above refer only to a declared **forcing-only interval-width threshold**, not to verified real forecast error.

## June 17 real-data diagnostic: all controls

June 17 was the earliest origin in the already inspected June Wilkins-pulse cluster with complete Wilkins and more than 99.9% Verona source support. Its new model outcomes had not been scored. This is a conditional diagnostic using observed future boundaries, not an untouched issued-forecast holdout.

The common native comparison contains 882 samples spanning 219.75 covered hours; the filtered comparison has 130 samples and 128 covered hours. Every alternative within each column uses exactly those samples. A 14-day window is 336 hours. Native target observations inside this window are complete, but surrounding target/filter support is not; no target gap was filled.

| Alternative | Native RMSE, m³/s | Godin RMSE, m³/s | Available native target samples | Available filtered target samples |
| --- | ---: | ---: | ---: | ---: |
| Persistence | 24.41482 | 17.09735 | 1344 | 318 |
| Old zero, anchored | 7.26604 | 3.82832 | 1295 | 235 |
| Old central, anchored | 6.10719 | 2.10148 | 1295 | 235 |
| Old central, absolute | 7.23493 | 3.70876 | 1295 | 235 |
| New translation, anchored | 6.22300 | 2.36196 | 1295 | 235 |
| New translation, absolute | 7.38877 | 3.95153 | 1295 | 235 |
| Strict storage, anchored | 5.96940 | 2.33104 | 931 | 144 |
| Strict storage, absolute | 7.01128 | 3.54808 | 931 | 144 |
| Retained state, held input, absolute | 7.01141 | 3.54829 | 1344 | 318 |

The held-input state continuation neither materially improves nor materially worsens matched accuracy. The strongest old central anchored control remains competitive; a state-retention result does not select a new geometry, offset or travel rule. The retained-state own-support RMSE is 8.342 m³/s on all 1,344 native observations, whereas strict absolute storage is 6.945 on 931; those different cohorts must **not** be compared as a regression or improvement. All own-support and common-support metrics remain in the receipt.

| Real forcing scenario | Mean interval width, m³/s | Maximum width, m³/s | Actual observations inside forcing-only band | Known inlet knots above frozen cap |
| --- | ---: | ---: | ---: | ---: |
| 2× recent maximum | 10.53 | 288.89 | 4.24% | 1 |
| 4× recent maximum | 21.06 | 577.78 | 4.39% | 0 |

These bands cover only missing-inflow assumptions. Once that uncertainty decays, the band collapses toward the model trajectory while measurement, geometry, omitted lateral and initial-state errors remain. The small observation-in-band fraction therefore demonstrates that this is **not a complete or calibrated forecast interval**; it is not a test of a claimed 95% probability product. One observed Feather-inlet knot exceeds the frozen 2× cap, and remains uncapped. The assumed bounds cannot be treated as universal physical limits for unknown values.

All matched crest and recession scores remain censored. A complete retained-state point series depends on assumed missing inputs and does not retroactively validate the earlier strict upper timing cohort. Flood-wave and water-particle/spill travel remain distinct.

## Conservation, audit and decision

All 46 stored ledger records pass scalar input-minus-output-minus-storage checks; some control ledgers repeat across cap cases and are not independent runs. The largest accumulated stage residual is 3.60×10⁻⁶ m³. An independent stdlib audit read the saved NPY arrays directly, recomputed all 18 matched score rows and common hashes, checked all eight artificial cases, and applied an independently implemented sequence of 24/24/25-hour moving means. No arithmetic mismatch was found. A separate agent reviewed causality, state initialization and the physical interpretation.

Four focused tests passed. The complete bounded job consumed 2.515555 CPU seconds and peaked at 154,435,584 bytes (about 147.3 MiB), with zero swap. The recorded launcher requested one CPU and 8 GiB, with automatic restoration of the normal worker; the weather timer remained active. The transient unit unloaded before property capture, so usage is taken from its retained systemd journal rather than misleading unloaded-unit defaults.

**Keep the research capability to preserve state and expose conditional uncertainty. Do not promote held-input values or these bands as operational forecasts.** The next needed work is uncertainty for actual operations/weather, initial state, measurement and structural water budgets, validated on further independent cases. The proposed separate Maryland active-volume experiment was deferred; no new spill coefficient or result is claimed in this tranche.

Canonical result directory: `/srv/fdmr-compute/research/whole-system-20261204c/results/river-support`. Local complete arrays and receipts: workspace-relative `outputs/river-support-increment/river-support`. Results SHA256: `00e4ea4c08f8bc0735b001e350f7e3f2fb6348c1d60035288fb47762fc3f6f18`; trajectories SHA256: `213e55d2d8ec811c76f20de4a80edee74b23745a01d44cac5a198337a34162f1`.
