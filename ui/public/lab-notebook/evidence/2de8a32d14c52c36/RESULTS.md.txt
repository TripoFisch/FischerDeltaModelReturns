# Internal-step processes dominate the long particle-path sensitivity

Keeping region exchange fixed at300 seconds does not remove the large
30-versus15-second differences. Internal processes dominate the tested changes;
they include advection, storage and routing, so this does not isolate a particular
ODE integrator bug. No production timestep was changed or selected.

The original24 control/E3 runs failed12 of72 declared fraction screens, with the
same failures in both branches. All8,064 hourly mass/handoff ledgers passed.
The screen requires the finer time-mean difference to be at most0.5 percentage
points and no larger than the coarser difference plus one parcel. These are
engineering checks, not observed accuracy or forecast skill.

The new experiment froze four additional control runs: Chipps and deep Richmond,
internal steps30 and15 seconds, exchange300 seconds,4,096 parcels, seed2027,
the same336-hour fields, zero spatial diffusion and storage enabled. Eight
existing exact controls supply the other comparison cells. All4,032 hourly
ledgers from these12 cases close with no missing/lost handoff mass.

| Comparison | Chipps Delta occupancy, mean absolute difference | Richmond outside-Gate inventory, mean absolute difference |
| --- | ---: | ---: |
| Internal60→30, exchange300 | 31.6166 pp | 8.0357 pp |
| Internal30→15, exchange300 | 10.2449 pp | 8.0357 pp |
| Exchange300→60, internal60 | 0 pp | 0 pp |
| Exchange300→30, internal30 | 0.9261 pp | 0 pp |
| Exchange300→15, internal15 | 0.5508 pp | 0 pp |

Chipps' fixed-exchange30→15 difference still reaches97.0947 percentage points;
at day7 it is97.0703 points. Exchange-only differences are smaller on average but
can briefly reach46.68 and22.92 points at internal30/15 seconds. They should not
be dismissed. First Bay handoffs remain142h/192h for Chipps30/15 regardless of
exchange, and absent/332h for Richmond30/15. Richmond's scored fraction curves
are exactly unchanged by exchange-only refinement at each internal step.

The independent [existing-log diagnosis](../coastal_flux_e3_audit/evidence/convergence-diagnosis.json)
already shows Richmond separating before any handoff:30-versus15-second Bay
x-position differences grow from0.086m at48h to2.91m at72h and2.01km at168h,
reaching13.90km before handoff at305h. These are x-coordinate differences, not
two-dimensional distances. The recorded Richmond x quantiles are identical within each case; full
two-dimensional co-location was not logged. A boundary-crossing displacement
can move an entire point-release cohort across an inventory indicator. Large percentage
differences alone do not quantify an environmental probability error, but the
long position separation prevents a claim of path convergence.

Zero diffusion does not disable stochastic junction selection, pool exits or
marsh storage. `MAX_DT` changes their update clocks as well as advection. The
same seed is not a matched stream of random events across step counts. The
experiment establishes that exchange cadence is not the main explanation for
these cases, while leaving the internal cause unresolved.

The four cases plus two sequential cached builds finish in145 seconds wall,
using251.613187 CPU seconds and226,193,408 bytes peak memory under2CPU/6GiB/
zero-swap limits. Scoring takes0.206433 CPU seconds. Two focused scoring tests
pass. The launcher acknowledgement timed out after30 seconds because its
oneshot service had not finished; the service continued, was not relaunched,
and completed successfully under its600-second limit. All raw output and
resource receipts are retained in [evidence](evidence/manifest.json).

Next work should test manufactured shoreline/reflection trajectories, audit
storage hazards and routing distributions across time steps, and then compare
positive-diffusion ensembles with identical physical release footprints.
Shorter time windows, several release phases and spatial displacement metrics
should separate truncation error from growing path separation and sharp
inventory boundaries. These are proposed tests, not runs performed here. Do
not choose a timestep because it flushes more material, or call E3/E4 a cure
for this shared numerical limitation.

[Full isolation results](evidence/results.json) retain every fraction, handed
mass, gain/harm and fixed panel. [Original24 results](evidence/coupled24-results.json)
retain their failed screens. [Execution](evidence/execution.json),
[archive verification](evidence/archive-verification.json) and [README](README.md)
provide exact reproduction and provenance.
