# Reconstructing a temperature forecast through the autumn transition

The [design](design.md), [archive declarations](pre.json) and [pre-evaluation seal](chosen.json) describe the study. The trials use previously published gauge data and archived forecast air temperatures. We issued no forecast. Each launch starts at 08 UTC. Use 111 consecutive daily launches beginning August 1 each year. Days 1–14 are fully future daily averages. The latest target ends December 3. Successive predictions share measured dates.

## Reference and transfer

The [seasonal forecast](../bay_thermal_source_20261229/methods.md) uses the fitted release and downstream heat responses from 2021 and 2022. The preexisting input reader requires the GEFS cycle initialized 20 hours before launch and checks both field and index publication timestamps. Each day uses three air values. Recorded water times do not establish when those readings were actually delivered. We reran individual first, middle and final launches, tested the effect of masking withheld observations and compared the earlier spring path against its archived output. All 7,980 valid Sacramento predictions on those [earlier dates](overlap.json) match exactly. The summer objective and short seasonal trend stay out of the autumn comparison.

For the new pulse adjustment subtract the harmonic seasonal reference before comparing the most recent eligible daily mean with the median of seven preceding means. Require five of those seven values. Limit this departure to ±1.5°C. Withhold the latest day for this correction, leaving the original seasonal forecast untouched. Multiply the departure by half the [spring fitted response](../bay_heat_memory_20261229/calibration.json) at this lead, attenuate by exp(−delay/3) with delay in days and subtract only where forecast air change has the opposite sign. Repeat using a [separate earlier autumn calibration](response.json) that regresses subsequent cooling on the same departure for the elapsed lead. Only history is supplied to the adjustment.

The front test needs three forecast days through the target. It compares their mean against the initial air estimate and requires at least 1°C in the opposing direction. The source alternative requires like signs at the head and local station. Apply the autumn response only to their difference with the weather condition satisfied. The unconditional pulse and reversed-sign response are controls. Leaving mixed branches unchanged means using the recorded Feather baseline while applying the treatment to Sacramento only. It does not create a new result for either river.

## Error and robustness

Give valid forecasts equal weights within each thermometer. Take the square root of the station average of mean squared errors. Keep the earlier rule of at least 18 hourly readings per day and repeat on complete days. Apply the prior [clock alternatives](../bay_thermal_source_20261229/methods.md), a one-hour publication embargo and joint perturbations of ±0.3°C in starting water and ±5% in starting flow. These stresses do not measure instrument accuracy.

For a paired uncertainty check, resample 14 consecutive launch dates at a time, with replacement from every possible contiguous block. Each draw uses the same launch dates for all gauges and all forecast versions. Use eight blocks truncated to 111 starts. Report the central 95% of differences from 2,000 draws, retaining the number with support at every gauge. The blocks overlap and share weather. They cannot establish future coverage or identify a release mechanism.

[2023 checks](stability-2023.json) · [2024 checks](stability-2024.json) · [2026 checks](stability-2026.json)

## Thermal screens and uncertainty

The [existing windows](../bay_thermal_source_20261229/exposure-plan.md) include their endpoints. Preserve the warm and cool sides, omitted observations and days within 0.5°C of either boundary. Count missed excursions and false calls separately. A weekly count needs seven valid paired days. The weekly probability score for a deterministic event prediction is its error rate. Empty event classes cannot validate a warning.

For nominal 80% day-14 intervals use the absolute temperature error at rank ceil(0.8 × (n + 1)), capped at the sample size. Require 20 previous errors. The earlier reference uses all 2023 errors at the same station. The adaptive version uses only errors in the current season whose targets ended at least a full day before the new launch. Compare identical support. The interval score adds ten times the distance outside the band to its full width. Smaller is better. A wider band can improve coverage without narrowing uncertainty.
