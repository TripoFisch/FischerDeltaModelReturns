# Emmaton numerical and output-operator diagnostic — December 4, 2026

Endpoint sampling accounts for much of the apparent excess error against raw
QUAL in this diagnostic. Smaller transport timesteps do not solve Emmaton's
excessive oscillation. Finer cells improve many daily scores and the analytic
tracer test, but retain local harms and cost substantially more. No production
sampler, numerical setting, source or physical state was changed.

## What the matched comparison now means

QUAL's channel-end output is its final channel parcel; our ordinary endpoint
output is the mixed junction. Adjacent end-cell averages are a useful diagnostic
of that distinction, not exact point observations or identical QUAL parcels.
Only Emmaton is an endpoint among these eight targets. All panels use identical
observations and clocks; the baseline exactly reproduced all 11,424 prior
full-history samples and every matched event.

Emmaton centered RMSE, in µS/cm:

| Reused window | Raw QUAL | Ordinary node, 200 m | End cell, 200 m | End cell, 100 m |
|---|---:|---:|---:|---:|
| Oct 3–17 | 762.4 | 887.7 | 741.7 | 759.1 |
| Oct 18–Nov 1 | 919.5 | 1,087.8 | 897.6 | 913.8 |
| Nov 2–16 | 1,021.2 | 1,219.8 | 1,000.3 | 1,017.3 |
| Nov 17–Dec 1 | 628.6 | 717.3 | 612.9 | 623.7 |

The end-cell diagnostic removes the excess versus QUAL in this centered-error
panel. Its 100 m results approach QUAL again. This is not proof that a changed
output alone fixes reality: the 200 m end-cell tidal amplitude remains
**1.79–2.25 times observed**, with crests **1.46–2.14 hours early**. QUAL has
similarly excessive amplitudes, 1.82–2.28, and early crests, 1.50–2.17 hours.
Coarse spatial averaging can lower an error score by damping an already
excessive signal. The node-versus-cell difference must not be described entirely
as a transport-dynamics error or a simple one-substep clock delay.

## Gains, harms and cost

All-station mean daily absolute error, µS/cm, using ordinary output:

| Window | QUAL | 200 m / C0.9 | C0.45 | C0.225 | 100 m / C0.9 |
|---|---:|---:|---:|---:|---:|
| Oct 3 | 815.65 | 827.40 | 830.26 | 831.74 | 821.22 |
| Oct 18 | 583.69 | 590.36 | 592.13 | 593.05 | 581.84 |
| Nov 2 | 600.74 | 609.99 | 614.07 | 616.19 | 603.21 |
| Nov 17 storm | 529.65 | 526.89 | 526.35 | 526.12 | 527.17 |

The 100 m case improves **25 of 32** station/window daily MAEs and worsens seven.
It improves 351 of 446 accepted station-days and worsens 95. Its aggregate storm
score is slightly worse. Both time refinements improve only eight of 32
station/window scores and worsen 24; the quarter-Courant case worsens Emmaton
centered error in every window. Neither refinement justifies a default change
to fix Emmaton.

Every station's daily-MAE change for 100 m minus baseline (negative improves):

| Station | Oct 3 | Oct 18 | Nov 2 | Storm |
|---|---:|---:|---:|---:|
| Old River, Bacon Island | -7.72 | -6.66 | -5.68 | -4.87 |
| Middle River | -2.34 | -3.68 | -4.33 | -2.01 |
| San Joaquin, Prisoners Point | -4.00 | -3.28 | -2.85 | -1.37 |
| Sacramento, Port Chicago | -10.83 | -9.74 | -8.75 | -5.30 |
| Sacramento, Collinsville | +2.47 | -4.70 | +7.78 | +2.78 |
| Sacramento, Emmaton | +1.10 | -0.72 | +1.03 | -1.20 |
| San Joaquin, Antioch | -12.12 | -26.75 | -29.29 | +8.26 |
| San Joaquin, Jersey Point | -16.01 | -12.60 | -12.17 | +5.24 |

All alternatives' station scores, harm counts and both operator panels are in
[the result summary](evidence/results-summary.json). Complete day/regime records
and traces remain in the compute/local archive identified in the execution
receipt. There are 42,455 common station/time samples and 446 accepted
station-days. The original Port Chicago observation support is retained: the
separate Martinez filtering experiment was not silently combined with this one.

| Case | Cells | Replay CPU seconds | Cost versus baseline | Maximum substeps |
|---|---:|---:|---:|---:|
| Baseline | 6,033 | 75.4 | 1.0× | 17 |
| Half Courant | 6,033 | 143.9 | 1.9× | 33 |
| Quarter Courant | 6,033 | 274.3 | 3.6× | 66 |
| Half cell length | 12,059 | 421.7 | 5.6× | 61 |

The successful gated batch took 8 minutes 26 seconds wall time. Each scientific
unit was capped at one CPU, 8 GiB and 45 minutes; three refinements ran in parallel
after baseline parity. Largest recorded unit memory peak was about 629 MiB.
No zero-swap limit was imposed; sampled active swap use was zero, not a guarantee.
The normal worker and GEFS collector were verified active afterward.

## Physical checks and retained failures

The analytic reversal uses exact cell-average Gaussian initialization and
integrated sinusoidal water flux. For zero physical dispersion, volume-mean
absolute error was 0.002726 at baseline, 0.004928 and 0.005931 for smaller
Courant limits, and 0.000597 at 100 m. The finer grid also reduced the error with
fixed physical dispersion from 0.0001272 to 0.00002434. Thus spatial refinement
improves these analytic controls even when field scores regress. Smaller
timesteps alone are not guaranteed to reduce error for this limited scheme.
One and ten serial channels agree to roundoff in the zero-dispersion control;
this does not validate arbitrary multiway junctions or cross-junction dispersion.
Uniform concentration is preserved exactly. The independent linear control
confirms the node's temporal reconstruction is not simply a full-substep delay.

Attempt e1 stopped at the first failing baseline interval: raw normalized inventory error
1.48045e-8 exceeded the original 1e-8 gate. Archived nonboundary water imbalance
independently accounts for its -0.617650518 EC-volume residual, leaving 5.70e-9
absolute unexplained. [The frozen amendment](amendment-1.json) retains raw errors
and failures while separately reporting that term and any actual volume-floor
term. It keeps the 1e-8 unexplained tolerance and the 1e-6 weekly raw tolerance.
Nine regression tests include an intentionally unexplained inventory change that
still fails. No balancing source or state correction was inserted.

All four histories retain **one raw interval failure**. Maximum raw interval
error is about 1.4805e-8; maximum weekly raw error is below 2.67e-9. Maximum
unexplained interval error is below 9.88e-13. Maximum imposed nonboundary water
imbalance is 0.001658 m³/s; all floor contributions are zero. The original
conductivity-volume ledger is therefore not exactly conservative. Integrated
unexplained residuals range from -8.31 to +901.81 against roughly 8.9e12 remaining
inventory; they are not silently reset. EC-volume is not kilograms of salt.
The subsequent e2/e3 shell-only failures (line endings and a stale helper name)
also remain archived; neither reached Python science execution.

An independent audit found **zero discrepancies in 571,520 scalar checks**,
covering 320 station/branch panels, 4,460 daily branch rows, 270 harmonic fits and
137,088 transport intervals. Its [source](evidence/independent-audit.py),
[receipt](evidence/independent-audit.json), [execution and hashes](evidence/execution.json)
and [first failed interval](evidence/first-failed-interval.json) are retained.
Reproduce the audit with `python independent-audit.py RESULTS --reference PRIOR_MATCHED_ARRAYS`.
The scoring replay is split into five downloads, each below 3.8 MB:
[core results, references and audit history](evidence/replay-core.tar.gz),
[baseline traces](evidence/replay-baseline.tar.gz),
[half-Courant traces](evidence/replay-time-half.tar.gz),
[quarter-Courant traces](evidence/replay-time-quarter.tar.gz), and
[100 m traces](evidence/replay-space-half.tar.gz).
Extract all five into the same empty directory, then run
`python independent-audit.py results --reference prior-matched`.
Its [member manifest](evidence/archive-manifest.json) hashes every file; the
[prepared declaration](evidence/declaration.json) identifies the larger HYDRO/DSS
forcing needed for a complete transport rerun.
An [archive-only verification](evidence/public-replay-verification.json) checked
all 57 unchanged member hashes across the combined downloads and repeated the
571,520 audit checks with zero discrepancies. This packaging change preserves
every scientific artifact and the original archive outside the repository.

## Decision

Define an explicit station observation operator, including the actual gauge
location and the distinction among junction mixture, channel parcel and cell
average, before changing publication, assimilation or gate-control callers.
Then address the excessive and early salinity oscillation shared with QUAL.
Retain the demonstrated analytic spatial benefit as evidence for selective
resolution studies; do not buy a 5.6× whole-network cost as an Emmaton fix.
These four reused, known-forcing windows on old depth-averaged geometry are
diagnostics, not independent validation or evidence of a 14-day forecast gain.
