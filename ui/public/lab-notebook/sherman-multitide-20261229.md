# Does a short missing mouth allow tide-dependent exchange near Donlon Island?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/sherman-multitide-20261229.html) · Bay-Delta water pathways · 2026-12-29 · completed

The putative middle crossing appears to rely on an already modeled waterway.

## Question

The coast response sheet and aerial views indicate an intermediate waterway between links 283 and 299. Model connectivity may be more important than simply matching gross width.

## Method

Use a mass- and momentum-conserving synthetic bifurcation off 299 to the midpoint of 284. Resolve the new junction explicitly if the hydraulic and tracer adapters both support it. Keep the same total capacity at uniform elevation. Use fixed split brackets based on relative opening width or declared symmetric split. No salt or velocity target is used to choose the ratio. Test the embedded zero-transfer topology against unchanged controls before any active effect. Stop on inconsistent source clocks, station mapping or unequal cross-section geometry. Keep this as a diagnostic if data cannot constrain physical bed levels or if the extra junction changes survey support.

## Measured

First check each against a physically identical no-change rerun. Require stable convergence, verified operations, nonnegative concentrations, a bounded water ledger and full-trace salt residual below 1e-6. Require channel water balance across the changed area, common timestamps and the same forcings. Require lower mean and non-worse median relative conductivity error overall and in week two, no 5% site loss in any of the seven bands, no loss in held-reading wins overall or at excluded sites, no loss of matched DSM2 full-period win counts, and no flow station more than 5% worse. Compare against both the guarded restart and any revised numerical control. A rough geometry estimate can justify a survey, never promotion on its own. Treat changed adaptive time steps and forcing operations as possible confounds.

## Results

The initial wet path near the middle crossing was about 2.36 km. Avoiding a 30 m buffer around represented channels increased the path to about 8.5 km. At 100 m one mask gave about 18.7 km and the other disconnected. Neither supported a separate middle path at 200 m.

As a positive control the western crossing remained connected at about 2.25 and 2.21 km under the same 200 m exclusion. Its strictest water mask lacks support at one endpoint.

## Physics

A second line drawn on this middle reach risks counting an existing path twice. Satellite water masks cannot establish channel bed elevation.

## Prediction

The middle fork had insufficient geometric support to justify remeshing or scoring it.

## Decision

Stop the intermediate shortcut before adding channels. Test the independent western crossing separately.

## Limitations

Use the existing six own-water development cases from August 19, September 3, October 3, October 18, November 2 at 08 UTC and November 19 at 12 UTC in 2026. Keep each original issue cutoff. The first five trace 336 hours and the last traces 332. For reconstruction, historical external forcing can contain information learned later. Do not touch protected cases. The physical control is the guarded initialization at 77abf861, with the same seven-day warm-up and the same 8 of 43 sites excluded from initialization. No competitor output may enter the solution. Cases are reused and their lead periods overlap. The observed times need not be the original delivery times. Site offset, depth, event-related gaps and instrument drift remain possible.

## Reproduction

Use the study guide and pinned inputs. Preserve the case clocks, station exclusions and earlier controls. Recreate intermediate arrays in separate private scratch.

## Record history

- 2026-12-29 · Registered the method and acceptance tests before looking at its results.
- 2026-12-29 · Recorded the results and the decision. No deployed settings changed.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/sherman-multitide-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/sherman-multitide-20261229.json)
