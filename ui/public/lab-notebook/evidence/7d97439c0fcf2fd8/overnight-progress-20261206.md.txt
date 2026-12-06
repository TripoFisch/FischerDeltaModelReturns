# Overnight progress — 6 December 2026

The clearest gain is reduced artificial spreading in the experimental layered
transport. We also isolated a separate hydraulic instability and obtained an
accurate, conservative solution of its fixed-geometry linear test problem.
Neither result yet establishes improved currents or spill trajectories in the
real Golden Gate. The operating regional defaults remain unchanged.

## What actually improved

| Test | Before | After | What the result establishes |
| --- | ---: | ---: | --- |
| Dye outside its original 1 km support after a reversing prescribed current, 125 m grid and advective Courant 0.002 | 48.31% | 25.84% | Less numerical spreading with the opt-in minmod scalar reconstruction |
| Dye beyond a further 250 m buffer in that same test | 29.26% | 8.36% | Less far-field numerical leakage; physical mixing was zero in this control |
| Scalar comparison across the complete manufactured matrix | Donor cell | All 96 case/profile/layer groups improve | Improvement against known solutions on the frozen support, including all 768 noninitial panels |
| Default native compatibility | Untouched implementation | Exact 7,795-record witness in both feature builds | Adding the optional scheme and diagnostic build does not silently select a new default |

The [transport report](../../tools/validation/gate_transport_candidate/RESULTS.md)
and its coupled follow-up retain all 94 coupled runs, 707 unchanged baseline
arrays and every numerical sensitivity comparison. Their water, salt and dye
ledgers close. Coupled retention changes are not automatically accuracy gains:
salt changes feed back on density, and the existing hydraulic timing anomaly
remains. Boundary and junction fallback cells still use the donor-cell update.
The [scalar follow-up review](../design/gate-scalar-next.md) specifies moving-water
and open-port accuracy controls before testing density feedback or selecting a
regional default.

The warmed API experiment measures about 1–2% default overhead and 39–44%
opt-in overhead in its channel fixtures. Junction timings are noisy. All
timings, exact binaries, failures and generated-download reproduction checks
remain available; no whole-model speed or browser-frame-rate gain is inferred.

## The hydraulic result and its next test

The [diagnosis](../../tools/validation/gate_hydraulic_diagnostic/RESULTS.md)
reproduces growth caused by a changing sequence of individually CFL-compliant
pressure/continuity steps. Equal partition fixes an exposed example but fails a
held-out changing-clock control. Closed inventories alone did not detect this
error.

The [midpoint prototype](../../tools/validation/gate_barotropic_midpoint/RESULTS.md)
preserves a common discrete energy and explicit boundary/source work. Its coarse
steps still have large trajectory errors. The follow-up keeps that method and
the same physical inputs, then tests fixed refinements and adaptive step
doubling against an independent exact solution. All original timestamps and
source case identities remain in the comparison; duplicate physical inputs
are not counted as new independent cases.

The [completed accuracy follow-up](../../tools/validation/gate_midpoint_accuracy/RESULTS.md)
passes its 2.5% maximum weighted state-error target for all 22 distinct
controls. All 66 ordinary runs and the intentional refusal control are retained.

| Time integration control | Worst maximum state error | Integration CPU seconds |
| --- | ---: | ---: |
| Fixed maximum step 0.125 s | 42.8816% | 59.17 |
| Fixed maximum step 0.0625 s | 10.9206% | 117.65 |
| Adaptive acceptance of two half steps | 1.60466% | 378.44 |

That is a numerical accuracy gain at 3.22 times the finer fixed control's
integration CPU cost in this experiment. Conserved energy alone had concealed
phase errors approaching 200% on some retained coarse-clock trajectories.
The reference solves the same fixed spatial model exactly; it does not remove
spatial error. Independent reconstruction checks 13,568,282 signed-error
values. All rejected trials book zero transfer and source work.

This is a fixed-positive-geometry, linear barotropic experiment. The next
implementation gate is a separate native test of changing depth, accepted
boundary transfers, restarts, friction and baroclinic coupling. Scalar and
hydraulic changes need separate controls before combining them. Then replay
real Gate geometry and forcing against the archived ADCP transects, with
matching clocks, measured depth support and north/south structure.

The [native integration review](../design/gate-midpoint-native-next.md) identifies
the next small implementation: a pressure/continuity trial returning identical
accepted face amounts to the hydraulic and scalar ledgers. Replacing only the
pressure update is insufficient. Recomputing flow from endpoint velocity, or
clipping it afterward in transport, would break the midpoint identity. The
proposal therefore rejects unsupported donor budgets before committing state
and keeps the existing default path intact. It is a proposed next experiment,
with no new native result claimed.

## What has not improved against reality

**Delta salinity:** the actual 11:05 UTC capture supplies 223 matched pairs
across eight sites. Free-run MAE is 441.50 µS/cm, initialized 472.37, native
cadence 486.14, and 24-hour repeat 229.75. Every earlier accepted pair remains
unchanged. The expanding support changes these aggregate scores; the forecasts
are frozen. The native-versus-free penalty is concentrated at Port Chicago.
All six scheduled T06–T11 captures completed. Two independent audit failures
exposed roundoff-sized sign differences in harm counts; their sources and
failures are retained. Separate amended auditors preserve every published score
and harm row, record the numerical ties, and pass 245,831 independent checks.
This is still early day-one support, with no newly established day-two or
fourteen-day skill. See the [arrival results](../../tools/validation/salinity_verification_arrivals/RESULTS-T11.md).

**Sacramento:** no new budget closure is claimed. The old median-storage
November transfer case retains an upper residual of −57.568 m³/s and lower
residual of +11.328 m³/s. Changing Verona alone moves error between those
reaches and cannot remove their −46.240 m³/s exterior sum. The next work is
independent boundary/operation data and connected-storage geometry, keeping
the existing event masks. These widths remain old gauge-section assumptions,
not a new floodplain survey. See the [boundary attribution](../../tools/validation/sacramento_boundary_attribution/RESULTS.md).

**Bay and Gate:** the historical February comparison still gives native SFBOFS
vector RMSE 0.573 m/s, versus 0.531 for the depth-uniform model control on the
same 670,138 supported cells. The modeled mean deep-minus-shallow vector has
the opposite sign to the measured mean contrast. That supports investigating
vertical shape and lateral structure; it does not justify replacing all real
shear with a uniform profile. See the [32-transect comparison](../../tools/validation/gate_current_followup/RESULTS.md).

**Offshore and other regions:** the current/coastal-join limitations remain.
Rhine and Columbia map, geometry and delivery checks establish that published
assets agree with their declared support. They do not establish a new current,
wave, salinity or fishing prediction benefit. The Columbia coastal-wave and
species-habitat work remains separately scoped research.

## Work that continues while the laptop is off

The bounded salinity observation timer runs under systemd on `bay-model`,
independently of this chat and laptop. It retains actual receipt times and
frozen forecast hashes; it does not refit the model. Its finite schedule and
read-only inspection commands are in
[final round status](../../tools/validation/salinity_verification_arrivals/STATUS-T11.md).
Public notebook updates remain a reviewed publication step.

The operational Delta publisher now reports requested, native and written
forecast time coverage separately. It exposes the frozen experiment's 19-hour
carrier shortfall without inventing extra data. [Issue 267](https://github.com/TripoFisch/FischerDeltaModelReturns/issues/267)
keeps genuinely longer issuance, source validity and provider availability as
unfinished work.

The larger reproducible notebook exposed a real deployment-capacity limit.
Older redundant releases and the old generated build were preserved and
hash-verified before reclaiming their original space. Current and immediate
rollback releases are protected. [Issue 269](https://github.com/TripoFisch/FischerDeltaModelReturns/issues/269)
tracks a permanent bounded storage and immutable-evidence reuse design.
The [release audit](release-audit-20261206.md) records the implementation review.
