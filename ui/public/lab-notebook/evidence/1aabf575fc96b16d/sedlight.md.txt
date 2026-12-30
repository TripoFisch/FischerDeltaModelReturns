# Can the riverbed store part of the sunshine that would heat the water?

Registered 2026-12-30T15:54:30.889889+00:00.

Does delayed return of penetrating sunlight reduce temperature errors without changing channel geometry or the daily energy supplied by the atmosphere?

In a shallow clear channel, some light may reach the bed. A layer of sediment can warm first and return heat later. This test routes only the penetrating sunlight through an additional energy account. It does not introduce the full conductive bed model tested earlier.

Freeze the earlier heat law and water flux. After issue route half the absorbed sunlight through a Beer-Lambert column. The other half remains in the water. Take the transmitted fraction exp(-k times depth) with k from the existing regional extinction expression and the time-varying modeled volume divided by top area. Treat the half share as a spectral sensitivity, not a field measurement. The full-network primary uses the clear-water limit (no suspended solids in the optical formula) to bound potential bed influence. A second treatment assumes a spatially uniform 25 mg/L. Neither claims actual sediment concentration. No later sediment measurements are used. The archive has complete sediment inputs at only three starts. Any use of those requires a separate question.

Use one finite store per channel with the thermal time of the diurnal skin depth, depth squared divided by diffusivity or 86400/pi seconds. Integrate its exponential response to constant input over each step. Seed the store from the earlier week of model geometry and light with a zero initial surplus. The seed is an explicit estimate of outstanding energy at issue. Charge no pre-issue heat change to water. Keep initial water identical. During the forecast charge the stored increment to the water and return released energy to that channel. No release or debit at a dry section. Check the explicit water and bed exchange against the start and end inventory and incident energy with relative closure below 1e-8. A third treatment starts with no stored heat at issue in the clear case. Preserve the common station, two-region and timing safeguards and record sensitivity of the day-night cycle. These are heat-storage sensitivity tests, not estimates of local bed absorption.

See [shared controls and decision criteria](design.md).
