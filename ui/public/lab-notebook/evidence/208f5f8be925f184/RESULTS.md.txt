# Matched coastal dye controls and supported-state accounting

Eight frozen control replays reproduce the previous native trajectories exactly.
All 2,688 hourly mass ledgers close with zero error; unknown tags and lost or
unsupported handoffs are zero. This is a better-supported diagnostic baseline,
not evidence that a new coastal carrier improves prediction. No candidate was
run: the separate constrained-carrier screen did not admit one.

## What was held fixed

The pulse locations, initial states, 105 forcing-file hashes, 4096 one-kg tagged
parcels, seeds, geometry, storage, 60-second default transport step, 300-second
exchange and Gate sampling, and 336-hour endpoint match the retained J controls.
The numerical core is unchanged from the independently audited final-contract2
source. Only a research harness and a read-only tag-support module were added.
Their three analytical tests pass, and every old output row remains exact after
removing only the explicitly declared additional diagnostics.

These are the previously declared surrogate releases, not a reconstruction of
the user's exact browser click. November 21 00:00 UTC is November 20 16:00 PST.
The Richmond release's old triangle annotation says 7168, but its unchanged XY
lies inside serialized triangle 7173; the native release uses XY. The pre-run
containment amendment records this metadata issue without moving the pulse.
The Chipps point retains its original 285.24 m snap from the requested point to
water. Both releases start within the physical Golden Gate mask.

## What the control does

Percentages below use the fixed 4096-parcel release. “Ever returned” counts tags
that have a detected supported return after a detected exit; it is not the
fraction currently inside. The final time is 336 hours after release.

| Site and mode | Seed | Currently supported outside Gate | Ever detected exiting | Ever detected returning | Known diverted parcels |
| --- | ---: | ---: | ---: | ---: | ---: |
| Richmond, diffusive |2027|36.2061%|60.0586%|58.1299%|0|
| Richmond, diffusive |2028|36.2793%|60.3516%|58.4473%|0|
| Richmond, diffusive |2029|35.3271%|60.4492%|58.4473%|0|
| Richmond, advection |2027|100%|100%|100%|0|
| Chipps, diffusive |2027|0.0244%|0.0244%|0%|2|
| Chipps, diffusive |2028|0.0244%|0.0244%|0%|1|
| Chipps, diffusive |2029|0.0732%|0.0732%|0.0244%|3|
| Chipps, advection |2027|0%|0%|0%|0|

Richmond's first detected diffusive exit occurs in a five-minute sample window
between 44.5 and 46.75 hours, depending on seed; the coincident advection control
first exits between 72 h 20 m and 72 h 25 m. The diffusive detected-exit conditional
median is approximately 121.67–122.00 hours. This median covers only the roughly
60% of parcels detected exiting, not the full released population. Short
excursions between samples can be missed, so these are detected-event windows,
not survey-accurate first crossing times.

Mean sampled inside occupation across every Richmond diffusive released parcel
is 299.89–301.07 hours out of 336. This is left-endpoint occupation at 300-second
cadence; it is not exact continuous residence. The advection cloud remains
coincident and does not establish an ensemble flushing probability. Zero explicit
diffusion does not eliminate all possible network routing randomness.

The physical Gate and the Bay/coast mesh join are different boundaries.
Richmond's diffusive controls reach a maximum hourly coastal-mesh inventory of
143–167 kg, only 3.49–4.08% of the release. Most of their outside-Gate dye is
still within Bay-owned nearshore water. The advection control reaches all
4,096 kg in the coastal mesh. A future join comparison must therefore report
actual coastal exposure as well as physical Gate crossings.

Chipps remains a weak test of the coastal join: virtually no dye gets outside
the Gate by the endpoint, and no hourly coast inventory is populated. That
result makes the Bay/Delta approach to the coast a separate priority; it does
not show that the offshore transport is right. The 1–3 diverted parcels have a
known terminal withdrawal fate and are excluded from active in-water exposure.
They are not ocean export. There are zero model-exterior exits in all eight
controls. The raw ledgers retain network, Bay, coastal and storage diagnostics;
the 128-tag spatial/storage sample must not be mistaken for a complete spatial
or pool inventory.

## What the new accounting changes—and does not

The historical harness could treat inactive mesh records as outside and
inactive network records as inside. The new diagnostic separates active
inside/outside, known terminal fate and missing/unknown tags. Unknown gaps
cannot create crossings; unique events and repeated gross crossings stay
separate. Individual transition windows and sampled exposure are retained for
all 4096 tags in every case.

Despite this stronger contract, legacy and supported exit/return counters
agree exactly at all 2,688 hourly records in this cohort. The accounting issue
therefore does not explain these trajectories. In particular, seeing most
of the Richmond mass inside on a flood does not mean it has never crossed
the Gate. Conversely, a detected exit is not permanent offshore removal.

## Decision and limits

Retain this baseline and protocol for a future eligible paired comparison.
No production carrier, default integrator, sampling density or UI was changed.
A candidate must still pass the complete physical cohort, the matched radar
screen and direct native sampler verification before same-binary control and
candidate dye runs. More flushing alone is not a scientific improvement.

These exposed retrospective model fields are not an as-issued forecast contest,
and no measured dye curve validates these numerical pulses. The parent study
separately assesses absolute carrier continuity and source-current accuracy;
closed particle mass ledgers do not prove that water flux or water levels are
physically consistent. Display dot density is not concentration.

The public bundle contains all original and instrumented raw ledgers, per-tag
sidecars, exact specifications, source manifests, executed source, build/test
logs, resource receipts and frozen declarations. Offline reproduction checks
136 payload files, all 8 cases and 2,688 ledgers without reading the frozen model
forcing. Every archived field hash was also checked before and after native
execution. See [README.md](README.md) for the distinction between reproducing
the public arithmetic and rerunning transport.
