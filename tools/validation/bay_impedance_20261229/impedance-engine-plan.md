# Would the whole changing-tide correction run faster with the same inputs?

Does the iterative result remain accurate and faster when the complete production correction handles real dry intervals and arbitrary fields?

## Design

The first pressure experiment’s cost projection assumes fallback steps cost the mean direct step. Here run the complete unmodified match_crossings workflow twice, changing only its potential solve in memory. Use a temporary subclass in the experiment process with no file edits. Both calls receive the identical arrays, native wet-edge normalization, old and new segment assignment, sea reaction, boundary recovery and float32 output. The alternative may use only current depth and static bathymetry. Do not assume it can access the harmonic decomposition.

Reuse one mean-depth stiffness factorization for conjugate gradients at each step. Assemble a pressure matrix from the real instantaneous depths. Use cold starts at tolerance 10⁻¹¹, up to 60 iterations. Preserve the unmodified direct solve for any node below 0.1 m, a non-draining active graph or numerical failure. Record fallback reasons and solve counts. Compare direct and candidate times including every construction and fallback. Exclude only generation of identical forcing input and checks after the returned results.

Require the unmodified native repeat to match the first direct archive’s output. Run three paired passes over the 506 original-grid stronger forcing steps in alternating order AB, BA, AB where A is the direct solver. Include the 97 milder development steps and both independent grid tests at least once. Include the same velocity correction for a control pair of surface and bed views on a small subset. Check that unsupported dry flow raises the same exception in both paths.

## Evidence and decision

Require all published water budgets, matched errors no worse than the moving-tide plan, no maximum velocity difference above 0.000001 m/s or incremental integrated section error above 0.001 m³/s, identical support, no new strong direction failures and a lower median whole-batch time on the 506-step period. Preserve any differences between projected and actual runtimes. This test uses already inspected forcing.

## Calendar and protection

This independent Sturgeon 2.1.3 experiment uses one CPU and up to 3 GiB on the designated compute guest. Offline only, using the three frozen 2021 survey-based meshes, existing tide equations and previously examined December 2026 model forcing from the passage study. No 2025, C97, protected field dates, new observations, agencies, calibrations, release files or deployments. The input discharges are known. Reserve each separate forcing and geometry for transfer until its declared comparison is fixed.

## Limits

The transport operator here uses model fields. Runtime on the shared compute guest is approximate. The code cannot establish a gain in true flow, coast stage or water quality.
