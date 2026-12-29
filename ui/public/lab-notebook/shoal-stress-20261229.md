# Can measured Bay shape determine how much energy the tide loses?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/shoal-stress-20261229.html) · Bay and coastal interfaces · 2026-12-29 · completed

The measured basin and a prior tide produced large differences in effective bottom drag without fitting individual Bay stations.

## Question

Does a tidal friction estimate based on the simulated local vector velocity explain the different damping needed on shoals and inside narrow straits?

## Method

Start with Sturgeon's rotating survey calculation from the Bay prism study. Retain its 60 m bathymetric source, separate connected cells inside each 600 m patch, Coriolis term, indicative eastern radiation condition, western tide normalization, 56 astronomical components and Manning n=0.020. The existing control uses one fixed speed of 0.5 m/s in the quadratic resistance law. Repeat the 1.0 m/s and 0.25 m/s fixed-speed controls. Report no numerical adjustments to field times, amplitudes, Manning values or the eastern boundary.

Initialize every face at the 0.5 m/s control. First apply an energy-equivalent single-component resistance using only the modeled principal lunar semidiurnal (M2) face velocity, 8/(3π) times the peak normal speed. Second, include the transverse complex velocity formed from area-weighted orthogonal faces of adjacent patches, and use the magnitude of the two complex amplitudes in this speed formula. This is the approximation used in the Dutch work. Third, preserve the relative phase of both vector components and estimate the cycle-averaged dissipation of each normal component directly. Compare unidirectional, 90° out-of-phase circular and aligned cases analytically first.

For a higher-risk alternative derive one energy-equivalent rate from all eight principal tidal constituents together. At each shared face use the reconstructed physical vector and compute the ratio of mean speed times squared normal velocity to mean squared normal velocity. Evaluate over the prior 362-day training interval from the fitted San Francisco astronomical harmonics M2, N2, S2, K2, K1, O1, P1 and Q1. Sample at regular two-hour intervals and compare the interval shifted by one hour. Retain the final pressure solution for each of the 56 frequencies. This preserves cycle-mean dissipation on the trial history but cannot generate every shallow-water overtide.

Calculate all rates before reading any replays for this study. Iterate by fixed half relaxation and stop at 30 iterations with no production fallback. Verify convergence, physical power, the normalization at San Francisco and a nonnegative local damping rate. Every retained solution must balance storage, face divergence, momentum and work to the original relative tolerance of 10⁻⁷. Use a target relative mismatch below 0.001 on current-weighted effective speeds and below 0.5 percent on integrated energy dissipation, or classify unsupported. Record the reference and modeled speeds by depth band, map M2 amplitudes over the survey and report the tidal prism and currents. Repeat the primary multiconstituent trial on the 300 m grid to assess whether narrow passages are robust.

## Measured

Require the stated numerical and energy tests. Check artificial directional examples by analytic integration, the real survey and a second resolution. Treat any calibration or convergence failure as unsupported. No operating selection or correction can be made from tide-only numerical checks.

## Results

Median representative speed increased from 0.155 m/s on faces shallower than 2 m to 0.732 m/s beyond 12 m in the 2022 prior. The eight-constituent treatment converged after nine iterations, with a relative energy mismatch of 0.0078%.

The main lunar tide displaced 1.52 billion m³ per modeled flood. All five treatments and both prior years passed the pressure, momentum, rotation, energy and normalization checks.

## Physics

The method represents average dissipation from multiple rotating velocity components on the prior history. It cannot establish the true instantaneous bottom stress.

## Prediction

Hydraulic convergence alone gives no prediction score. The linked level and current checks use separate decisions.

## Decision

Retain this dissipation estimate for research on the Bay shoreline and the depth-averaged flow. Keep operations unchanged.

## Limitations

The survey is a spatially aggregated approximation at mean sea level. Vertical stratification, density-driven flow, wind, steady discharge, convective inertia and movement of the shoreline are absent here.

A physical model test cannot authorize an operational change. No deployment.

## Reproduction

Run quickcheck.py for the compact numerical audit, then use the linked replay guide for the complete computation. The input index distinguishes historical publications, station files and code identities.

## Record history

- 2026-12-29 · Registered hypotheses, calendar and acceptance rules before the calculation.
- 2026-12-29 · Retain this dissipation estimate for research on the Bay shoreline and the depth-averaged flow. Keep operations unchanged.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/shoal-stress-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/shoal-stress-20261229.json)
