# Can measured Bay shape determine how much energy the tide loses?

Does a tidal friction estimate based on the simulated local vector velocity explain the different damping needed on shoals and inside narrow straits?

## Design

Start with Sturgeon's rotating survey calculation from the Bay prism study. Retain its 60 m bathymetric source, separate connected cells inside each 600 m patch, Coriolis term, indicative eastern radiation condition, western tide normalization, 56 astronomical components and Manning n=0.020. The existing control uses one fixed speed of 0.5 m/s in the quadratic resistance law. Repeat the 1.0 m/s and 0.25 m/s fixed-speed controls. Report no numerical adjustments to field times, amplitudes, Manning values or the eastern boundary.

Initialize every face at the 0.5 m/s control. First apply an energy-equivalent single-component resistance using only the modeled principal lunar semidiurnal (M2) face velocity, 8/(3π) times the peak normal speed. Second, include the transverse complex velocity formed from area-weighted orthogonal faces of adjacent patches, and use the magnitude of the two complex amplitudes in this speed formula. This is the approximation used in the Dutch work. Third, preserve the relative phase of both vector components and estimate the cycle-averaged dissipation of each normal component directly. Compare unidirectional, 90° out-of-phase circular and aligned cases analytically first.

For a higher-risk alternative derive one energy-equivalent rate from all eight principal tidal constituents together. At each shared face use the reconstructed physical vector and compute the ratio of mean speed times squared normal velocity to mean squared normal velocity. Evaluate over the prior 362-day training interval from the fitted San Francisco astronomical harmonics M2, N2, S2, K2, K1, O1, P1 and Q1. Sample at regular two-hour intervals and compare the interval shifted by one hour. Retain the final pressure solution for each of the 56 frequencies. This preserves cycle-mean dissipation on the trial history but cannot generate every shallow-water overtide.

Calculate all rates before reading any replays for this study. Iterate by fixed half relaxation and stop at 30 iterations with no production fallback. Verify convergence, physical power, the normalization at San Francisco and a nonnegative local damping rate. Every retained solution must balance storage, face divergence, momentum and work to the original relative tolerance of 10⁻⁷. Use a target relative mismatch below 0.001 on current-weighted effective speeds and below 0.5 percent on integrated energy dissipation, or classify unsupported. Record the reference and modeled speeds by depth band, map M2 amplitudes over the survey and report the tidal prism and currents. Repeat the primary multiconstituent trial on the 300 m grid to assess whether narrow passages are robust.

## Evidence and decision

Require the stated numerical and energy tests. Check artificial directional examples by analytic integration, the real survey and a second resolution. Treat any calibration or convergence failure as unsupported. No operating selection or correction can be made from tide-only numerical checks.

## Calendar and protection

Offline research alongside Sturgeon 2.1.3. Reuse the publicly identified terrain and the NOAA CO-OPS records from the earlier Bay strait and coastal shelf experiments. For river diagnostics only, allow California DWR Dayflow water-year files 2021 through 2024 filtered to calendar dates in 2021, 2023 and 2024. Exclude any water-year 2025 file, even when the UTC forecast starts in 2024. The already staged 2024 Freeport USGS discharge from 1 January through 16 September is a separate diagnostic. Do not request other measurements. Use the original annual windows and eligibility rules. The 2022 fit through December 28 drives the 2023 development and 2024 transfer replays. A separate 2020 fit through December 27 drives the earlier 2021 check. The clock cutoffs and region exclusions of those studies still apply. Do not use 2025 or protected C97, Delta or other holdout data. No deployment.

The timestamps constrain access in each reconstruction. Historical data may include corrections and do not establish actual first receipt. This is a new method on previously examined years. Those years are not new blind observations. Report every eligible gauge, current meter and failure. Distinguish depth-integrated flux from point readings and numerical conservation from agreement with the world. Do not calibrate against any evaluation window.

## Limits

The survey is a spatially aggregated approximation at mean sea level. Vertical stratification, density-driven flow, wind, steady discharge, convective inertia and movement of the shoreline are absent here.
