# Can the low-flow tidal front move without excess numerical diffusion?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/delta-cloud-oscillator-20261229.html) · Bay-Delta water pathways · 2026-12-29 · completed

A known oscillatory solution confirmed that fewer steps do not always improve accuracy.

## Question

A pressure-driven oscillating front should remain nearly reversible in the limit of vanishing physical diffusion. Mean error can obscure numerical attenuation.

## Method

Use a finite straight periodic surrogate with a closed mass account and reversible motion to compare native and alternative step clocks. Measure harmonic damping and phase against Fourier evolution including the specified dispersion. Contrast coarse and refined grids with matched velocity, both distorted and sinusoidal tides and an immobile control. Use a prescribed smooth initial gradient. Keep numerical tests distinct from field outcomes.

## Measured

Check bounds and closure to 1e-9 relative, no signed crossover at zero motion, and convergence under mesh refinement. Do not use this idealization alone to authorize a change.

## Results

With 75 m of dispersion length and an undistorted reversing tide, the centered error fell from about 0.00464 at 48 cells to 0.000009 at 384. At 96 cells the freely implicit solution was better than centered, at 384 it was worse.

Across 324 cases the mean inventory drift was under 2 × 10⁻¹⁵. The zero-motion field was unchanged. A separate unequal-volume pair checked the decay of the contrast.

## Physics

The Fourier test separates truncation error from hydraulic uncertainty. Its advective face is periodic and free of nodes.

## Prediction

The test omits branches and wetland exchange. It cannot establish the right time step in a real river.

## Decision

Keep the manufactured tide and analytic pair as numerical tests.

## Limitations

Periodic controlled numerical experiment without real field boundaries.

Periodic controlled numerical experiment without real field boundaries.

## Reproduction

Use the study guide and pinned inputs. Preserve the case clocks, station exclusions and earlier controls. Recreate intermediate arrays in separate private scratch.

## Record history

- 2026-12-29 · Registered the method and acceptance tests before looking at its results.
- 2026-12-29 · Recorded the results and the decision. No deployed settings changed.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/delta-cloud-oscillator-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/delta-cloud-oscillator-20261229.json)
