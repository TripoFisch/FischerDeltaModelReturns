# Does a moving flood front require momentum beyond a shared water level?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/delta-flood-field-20261230.html) · Bay-Delta water pathways · 2026-12-30 · completed

A conservative moving-front calculation reduced depth error from 18.64 to 15.54 mm across three laboratory releases. It also arrived closer to the measured times, but sampled peaks over both raised beds got worse. An independent Delta pond record shows why a surface budget alone cannot recover storage.

## Question

Can we independently check stage and wetting timing under measured or controlled inflow and outflow, and which physical simplifications fail?

## Method

Seek openly available simultaneous flow, operating and water-level evidence from a managed Delta site through 2024, following the prior pump and New Hope studies. Require a defined outlet, paired stages and inflow or initial storage before inferring a hydraulic control. Electrical estimates and asynchronous chemistry do not count. Avoid protected dates.

If no such local set is available, use a published independent wetting or draining experiment with geometry, initial conditions, measured water-level or arrival series and documented boundaries. Prefer a dam-break benchmark on a dry reach with a raised bed or reflection. Require direct measurements, source timing and traceable conversions. Do not substitute another model's output as an observation.

Compare a fully redistributed volume-only bound with a moving wet front. Use the existing floodplain numerical method when setup permits. Otherwise implement and label an independent numerical reference. Fix source-specific equations, boundaries, cutoffs, grid refinements and quality controls before evaluating new outcomes. No fitted roughness, gate timing or sensor shifts.

## Measured

Report arrival or recession, time-matched depth error, peak and support for each usable station, including adverse results. Check time and grid sensitivity, conservation, nonnegative depth and a no-motion or exact control. If source support fails, retain the limitation and do not manufacture inputs.

This is a bounded retrospective hydraulic comparison. Preserve raw sources privately and record source URLs, hashes and reproducible offline checks. No forecast score, setting, outlet or release change.

## Results

On 765 matched observations outside the obstacles the one-dimensional semi-implicit reduction missed 64 wet or dry labels. A conservative HLL scheme missed 23. Per-bed depth errors fell from 13.94 to 9.34 mm on the flat bed, from 19.99 to 17.61 mm for the 45 mm rise and from 21.98 to 19.68 mm for the 75 mm rise. Instantaneously redistributing the same remaining volume missed by 70 to 78 mm.

All 27 first wet samples were paired. Arrival errors on the three beds fell from 0.651, 0.653 and 0.478 seconds to 0.047, 0.116 and 0.207 seconds. Peak error increased from 20.66 to 23.98 mm and 25.34 to 26.32 mm on the raised beds. Including real terrain helped the overall result yet raised downstream depth error on both humps.

Changing only the dry cutoff from 10 to 1 mm gave 18.52 mm depth error. HLL retained its advantage across mesh, time and opening controls. Against an exact dry-bed solution at 0.30 seconds on a 10 mm grid, mean fan error was 2.53 mm versus 19.47 mm for the semi-implicit reduction. All 72 laboratory runs closed the water budget within 1e-9 m³.

The USGS East Pond screened mean net surface influx at Twitchell Island was equivalent to 26.3 mm/day. The magnitude of the mean storage term was only 1.0 mm/day. Seepage was calculated as a residual. Two of 170 extracted numeric rows exceeded rounding tolerance. Daily and lagged comparisons were withheld.

## Physics

Moving water with momentum matters at a rapidly advancing front. Transferring net surface inflow directly to storage can also fail when subsurface fluxes are substantial.

## Prediction

No forecast or operational model was scored.

## Decision

Retain the conservative face flux as a research candidate. Require independent downstream peak tests, native scheme transfer and water and tracer closure before adoption. No model settings changed.

## Limitations

This reduced smooth-channel comparison cannot establish field timing, roughness, pump controls, site connections or coupled 2D performance. The open outlet, gate movement and measurement conventions are approximate. Later image samples can be a second apart.

The Twitchell pond was supplied by siphon. The table did not verify complete hourly coverage for each numeric daily row. No independently measured seepage or matched emergency pump record was recovered.

## Reproduction

Follow README.md with the public flume tables, apparatus paper and USGS pond report in a private external directory. Run verify.py and east.py offline. The verified record pins scripts, source and output hashes.

## Record history

- 2026-12-30 · Registered direct measurement and controlled experiment criteria before searching for new observations. The prior Twitchell and New Hope records lacked local paired stages and measured pump schedules.
- 2026-12-30 · Fixed flume controls before scoring, ran both independent checks, registered East Pond screening before reviewing its rates and retained only the verified support. Corrected the field protocol source link.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/delta-flood-field-20261230.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/delta-flood-field-20261230.json)
