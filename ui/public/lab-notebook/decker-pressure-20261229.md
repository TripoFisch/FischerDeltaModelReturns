# Can a density front push salt across Horseshoe Bend?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/decker-pressure-20261229.html) · Bay-Delta river hydraulics · 2026-12-29 · completed

The tested density-driven currents barely changed the tidal errors and did not reproduce a single paired daily range contrast.

## Question

Could lateral differences in density drive opposing currents near the bed and surface, changing the tide at the Emmaton pier?

## Method

Use the grouped six-stream bend-memory control in reach 495 at the original matched channel distance. Keep the original section sampling for the whole-network score. Record upper, lower and mean left-bank predictions as separate diagnostics. A flat-density run must reproduce the existing memory solution. Require a neutral area-only partition within 1e-5 µS/cm.

Use the existing conversion from conductance to practical salinity and density at common temperature. At each interface between adjacent strips, take the difference in hydrostatic pressure forces at one-quarter and three-quarters depth, removing the depth mean. The resulting upper acceleration toward denser water is g H Δρ̄ / (4 ρ₀ Δy), with opposite acceleration below. Depth H is the section average, ρ₀ = 1000 kg/m³, Δy is one third of section width and ρ̄ the local mean density of both halves.

Drive a closed, volume-conserving circulation around the four adjacent cells. Integrate linear friction implicitly over each five-minute step with relaxation time H/u*. Retain bend circulation, vertical and lateral diffusion. Test two alternatives. First use stable vertical damping with conservative adjustment for an inverted water column, keeping the new circulation. Second remove bend circulation and retain the density-driven circulation plus original diffusion to isolate competing lateral forces. A density-blind numerical control must recover the original outcome.

Report contrast, the peak inferred transverse velocity and section conservation alongside all original-target scores. Reject an unbounded or density-unstable mechanism even for an apparent improvement. Repeat controls for a density gradient with reversed sign and a uniform tracer.

## Measured

Use six historical starts at 43 conductivity sites, eight excluded in initialization. Check five-day and longer errors on three paired QUAL dates. Compare six paired daily ranges and means under both clock definitions. See the frozen plan for sampling rules, support, vetoes and controls.

## Results

Adding lateral pressure to the bend model lowered Emmaton’s full-period error by a median paired 0.0595% relative to the single section, but lost to the existing six-stream control on all six starts. Peak added transverse velocity stayed below 0.0136 m/s.

Stability-dependent mixing also lost to the six-stream control six times. Removing bend circulation won four out of six comparisons to that control. No variant met either the regional rule or the signed daily layer criterion under either clock.

All three kept 14 of 21 nominal and 10 of 15 narrower full-period QUAL wins. The held-reading count stayed 96 out of 231. Unchanged win counts masked increases in the average errors.

## Physics

Two closed circulation loops transferred a conserved inventory between strips. No field evidence fixes the local lateral gradient at this pier.

## Prediction

All three missed the size and sign criteria for the vertical difference. None improved the network enough.

## Decision

Reject these pressure-only explanations of the pier error. Keep the static control.

## Limitations

Observations at Suisun Cutoff support a possible mechanism. They do not establish lateral density fronts at Emmaton. These are reduced tracer experiments with fixed axial water, not a three-dimensional momentum calculation.

These development windows were examined previously. Historical forcing can include reconstructed values. No protected holdout or production change.

## Reproduction

Use the study's reproduction guide and input receipt, with the original guarded water packages for complete replay. The observations and compact Emmaton predictions are sufficient to check individual readings after the public inputs are restored.

## Record history

- 2026-12-29 · Registered the physical hypothesis, controls and checks before calculation.
- 2026-12-29 · Reject these pressure-only explanations of the pier error. Keep the static control.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/decker-pressure-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/decker-pressure-20261229.json)
