# Could deep salt travel upstream under an outgoing surface current?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/decker-counterflow-20261229.html) · Bay-Delta river hydraulics · 2026-12-29 · completed

The simulated deep current opposed the surface current on two of 78 complete tidal days. The extra circulation did not improve the pier’s predicted salt response.

## Question

Does a longitudinal density difference drive enough opposing flow in Horseshoe Bend to produce the observed layer contrast?

## Method

A historical DSM2 review describes occasional opposite residual currents near Emmaton. Test an axial forcing independently of the earlier cross-channel pressure experiment. Preserve all existing grouped memory channels and all endpoint and substep flux balances. Use the model's current conductance before the step, converted to practical salinity and density at common temperature. No observation enters the momentum calculation.

Take a centered finite-reach pressure difference between first and last axial cell centres. With equal half-depths use upper acceleration g H (ρlast − ρfirst) / (4 ρ₀ Δx) and opposite bed acceleration. Dampen the current with H/u* using each section's Manning velocity scale on the combined through and previous exchange velocity. Use a backward linear friction step on the old coefficient. Apply a spatially constant discharge adjustment with opposite signs at the two depths and the same adjustment at each end of the reach. A density-blind control must reproduce grouped memory exactly.

Test a section-wide density gradient and depth first. Alternative one uses the three separate strips' depths, fluxes and gradients. Alternative two combines independent strip gradients with the earlier stable-density vertical damping and adjustment for heavy water over light water. Leave bend circulation unchanged. Compare bank layer signs at both clocks and the whole network at the original section. Record the frequency and magnitude of opposite whole upper and lower instantaneous flows and 25-hour mean flows, as well as each layer's end continuity. Reject any change in combined water, adjusted discharge divergence above 1e-8 m³/s or fewer than four whole-period wins against the static memory calculation.

## Measured

Use six historical starts at 43 conductivity sites, eight excluded in initialization. Check five-day and longer errors on three paired QUAL dates. Compare six paired daily ranges and means under both clock definitions. See the frozen plan for sampling rules, support, vetoes and controls.

## Results

A single gradient, separate gradients for the three channel strips and separate gradients with density-dependent vertical mixing all produced opposing 25-hour layer discharges in the same two blocks, one on the 3 October run and one on 2 November. The largest added speed was 0.0135 m/s. The whole-section fluxes balanced to 1.43 × 10⁻¹⁴ m³/s.

Full-period median paired RMSE changes relative to a single section were −0.0562%, −0.0559% and −0.0341%. The static six-stream control achieved −0.0607%. Each new variant lost to that control on all six starts.

No signed mean or range contrast came within a factor of two on any of the six paired days at either clock convention. The regional and competitor checks did not support promotion.

## Physics

The effect is small and infrequent in this modeled branch. Measured residual shear elsewhere in the river does not verify a current at the pier.

## Prediction

None met the registered four-win requirement against the six-stream control.

## Decision

Reject the three tested density-driven axial adjustments. Retain the original research control.

## Limitations

Historical measurements in the river motivate a test. The pressure estimate is a reduced two-layer sensitivity and may differ from local currents at the side-arm pier. Counterflow counts are not a proxy for predictive skill.

These development windows were examined previously. Historical forcing can include reconstructed values. No protected holdout or production change.

## Reproduction

Use the study's reproduction guide and input receipt, with the original guarded water packages for complete replay. The observations and compact Emmaton predictions are sufficient to check individual readings after the public inputs are restored.

## Record history

- 2026-12-29 · Registered the physical hypothesis, controls and checks before calculation.
- 2026-12-29 · Reject the three tested density-driven axial adjustments. Retain the original research control.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/decker-counterflow-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/decker-counterflow-20261229.json)
