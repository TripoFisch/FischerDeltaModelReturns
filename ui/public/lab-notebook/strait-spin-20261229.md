# Is drying of a side channel a startup transient?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/strait-spin-20261229.html) · Bay and coastal interfaces · 2026-12-29 · completed

A gradual start removed an artificial dry bank and restored the missing September test without changing the scored forcing.

## Question

When the mapped reach lengths change, do the banks still run dry after a gradual start?

## Method

The original 96-hour control ran dry on September 29, 2023, around six hours after starting. Keep it unchanged. For all routes repeat with the same astronomical forcing but add a 24-hour prelude, smoothly blending from mean water level to the existing tide with a half-cosine weight and ramping in river flow by the same factor. Follow that prelude with exactly the original 96-hour forcing. A second test uses a 48-hour extra prelude. No later observations enter either wave.

Use the extended control, all route lengths alone, San Pablo length alone and both strait profiles with full mapped lengths. Compare equal-duration controls and keep every numerical failure. For the originally failing runs also try a vertically deeper −4 m split by interpolating a breakpoint in the original section geometry without changing its area. Hold 96 hours of warmup in that distinct test.

## Measured

Use 22 California-input windows, both time steps and the same hydraulic, local station, and archive criteria as the original study. To call an event a starting transient require both ramp variants to survive at unchanged split height, less than 1 mm RMS difference in scored water levels between the warm starts, and no drying or continuity failure. A deeper split alone tests a different physics assumption. Mark one arm missing throughout any band if it fails at one launch.

## Results

Both 24-hour and 48-hour preludes before the same 96-hour warm-up kept the bank wet. Their largest forecast RMS difference was below 0.001 mm.

With paired strait profiles and all six mapped lengths, Port Chicago error fell from 14.07 to 10.97 cm and from 14.60 to 12.86 cm. A separate 4 m split gave 10.51 and 12.76 cm.

In the short December comparison the deeper split still lost on tide shape, 10.47 cm against 8.03 cm for SFBOFS.

## Physics

Abrupt forcing at startup caused a numerical transient here. The check does not demonstrate continuous natural inundation of the bank.

## Prediction

The restored comparison passed both step sizes. The lower inland error needs a second station and current check.

## Decision

Use the shorter smooth prelude for subsequent experiments. Verify the mapped route and both partition depths at Martinez.

## Limitations

The original chronology, hydrograph and survey remain fixed. A converged calculation cannot prove a bank is permanently wet. Survey widths can include side pools unavailable to along-channel flow.

Historical measurements can have been revised. First receipt is unverified. No deployment.

## Reproduction

Use the supplementary replay guide with the original station, terrain and forecast receipts. Check paired support and timing in the registered plan before reading the reported comparisons.

## Record history

- 2026-12-29 · Registered hypotheses, calendar and acceptance rules before the calculation.
- 2026-12-29 · Use the shorter smooth prelude for subsequent experiments. Verify the mapped route and both partition depths at Martinez.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/strait-spin-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/strait-spin-20261229.json)
