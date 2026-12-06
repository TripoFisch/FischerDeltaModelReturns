# Stable and time-accurate within a fixed manufactured model

All frozen checks pass: 66 ordinary runs complete and the single intentional
cap control refuses after two trials with bitwise unchanged state and zero
booked water/source/work. There are no unexpected failures, timeouts or omitted
cases. Thirty original source IDs map to 21 exact graph inputs; a separate
normalized oscillator brings the distinct control count to 22 per method.

Every adaptive control meets the declared **2.5% maximum weighted state-error
target**, on every original timestamp. The worst observed error is **1.60466%**.
The comparison is to the exact solution of the same fixed spatial
discretization, including continuous forcing for the prescribed-work case.
It is not a continuum, native Layered Gate or observed-current accuracy claim.

## Accuracy and cost

| Method, all 22 distinct controls | Worst maximum relative state error | Integration CPU seconds | Midpoint solves |
|---|---:|---:|---:|
| Fixed maximum step 0.125 s | 42.8816% | 59.17 | 776,703 |
| Fixed maximum step 0.0625 s | 10.9206% | 117.65 | 1,543,853 |
| Adaptive two-half-step acceptance | 1.60466% | 378.44 | 4,938,942 |

The adaptive method is more expensive: 3.22 times the integration CPU time of
the finer fixed control across this cohort. It evaluates one full and two half
steps per trial, accepting the fine pair without extrapolation. These are
single-run timings, not a general performance benchmark. All fixed-refinement
error-reduction gates pass. The null-mode comparison remains at the numerical
floor and is handled by the predeclared floor rule, with its values retained.

## Comparison with the unchanged first stage

The first-stage receipt reported final errors. A separately labeled post-run
comparison now evaluates its exact retained states on **every original
timestamp** using the same frozen Stage2 reference. Original scores and
witnesses remain unchanged. The unrefined midpoint reaches almost 200%
relative state error during each retained-clock trajectory, despite conserving
energy. Its smaller endpoint errors sometimes conceal accumulated phase wraps.

| Original midpoint control | Stage1 maximum error | Adaptive maximum error |
|---|---:|---:|
| Coupled15 early | ≈200% | 1.60453% |
| Coupled30 early | ≈200% | 1.60322% |
| Coupled30 terminal, separate 324 s problem | ≈200% | 1.53908% |
| Coupled30 equal / replay30 equal, identical full input | ≈200% | 1.60167% |
| Coupled30 half-CFL early | ≈200% | 1.58366% |
| Coupled60 early | ≈200% | 1.60466% |
| Replay30 early | ≈200% | 1.60318% |
| Finite columns | 34.1384% | 1.59780% |
| Nonuniform geometry, either orientation | 54.3951% | 1.27765% |
| Prescribed work | 4.49848% | 0.89211% |

All nine periodic phase cases and the null mode remain in the full comparison,
not only the examples above. All 30 original IDs, including the mathematical
kick/drift trajectories that became nonphysical, remain available. Those
nonphysical continuations are not used as evidence of hydraulic accuracy.
Unwrapped phase is reported only on resolved periodic phase-control clocks;
other families retain wrapped phase and signed state/amplitude errors.

## Accepted bookkeeping and independent checks

Maximum original-interval/prefix water residual is 3.92e-8 m³, momentum residual
9.87e-16 m/s, energy/work residual 4.59e-11 m⁵/s², and solve backward error
4.43e-16. The energy metric is physical energy divided by constant density.
All frozen tolerances pass. Accepted-half depth and local residual extrema
also pass, explicitly labeled as producer summaries.

The 22 adaptive ordinary runs retain 19 rejected trials. Each rejected trial
has zero committed transfer/source/work and unchanged committed energy.
The separate cap test retains two further rejects and six solves, with zero
accepted steps. The original timestamp support is exact; no interpolation or
mask trimming is used. The estimated error budget is checked separately from
the actual reference error, so estimator compliance cannot substitute for the
accuracy target.

The numerical batches consume 568.88 CPU seconds in total; the fixed scorer
uses 16.78 further CPU seconds. Peak numerical-batch memory is 531.75 MB.
Resource receipts include all batch clocks and limits, proving sequential
execution. Raw plus signed-error numerical arrays total 844.88 MB before
compression, below the declared 2 GB cap. No frozen source correction or
parameter adjustment was made after execution began.

## What remains unproved

The error norm is global and physically weighted. A 2.5% norm target is not a
2.5% pointwise velocity/level guarantee; signed component errors and maxima are
retained. The shared energy proof requires fixed positive coefficients.
Recomputing cross sections with depth, changing stratification, wet/dry
limiting, nonlinear momentum, physical mixing, friction/wind and coupling to
the real Bay/coast remain outside this experiment. Spatial dispersion is
unchanged. The adaptive estimator is asymptotic and has been checked on this
finite manufactured cohort, not proved reliable for every future forcing.
The result supports continued numerical development; production defaults and
native/scalar code remain unchanged.
