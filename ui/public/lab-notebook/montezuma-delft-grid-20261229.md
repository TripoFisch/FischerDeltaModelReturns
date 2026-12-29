# Will equal wave steps improve a measured Dutch bend?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/montezuma-delft-grid-20261229.html) · Suisun Marsh · 2026-12-29 · completed

In a measured Dutch U-bend the new explicit time step removed the spurious level swing. The bend pressure still missed the 1 mm accuracy target.

## Question

Under unchanged forcing, do time sensitivity, cost and measured surface pressure agree better on a second physical flume?

## Method

Reconstruct the Delft bend on rectangular grids. Check every measured surface at the original seven sections using an unaltered outlet and inflow.

## Measured

Signed outer-to-inner differences, absolute levels, timing sensitivity, dissipation, stability and compute cost.

## Results

All 32 runs passed volume and depth checks. Paired still-water, semi-implicit, repeat and undivided runs matched exactly. Relative volume imbalance stayed below 1.1 × 10⁻¹⁴.

At 0.10 s on the 10 cm mesh, the largest late level swing fell from 6.848 to 0.033 mm. Bank-to-bank differences versus 0.0125 s fell from 0.1316 to 0.000043 mm RMS. All four tested coarser clocks improved against that time reference.

Median CPU was 7.25 s versus 7.75 s per 240 s of flow, a 6.9% increase. Median elapsed time was 7.93 versus 10.68 s on the shared guest.

On the 10 cm mesh, the original and candidate transverse RMSE against seven measured pairs were 1.70 and 1.79 mm. The original still oscillated. The candidate missed the 21 absolute levels by 20.17 mm RMS. Even the 8.5 cm mesh missed transverse levels by 1.47 mm. Dropping the partly obscured first section brings that to 0.96 mm but all seven were required.

The independent finite-response analytical calculation previously achieved 0.49 mm on the same transverse pairs. A smaller time-step error does not replace that physical test.

## Physics

The change improves integration of the same water equations for this unsteady numerical case. The remaining error depends strongly on horizontal mesh size and appears in both integration modes. Stair-step walls, outlet treatment and depth-averaging remain potential causes.

## Prediction

The seven-section pressure criterion failed, even after the time dependence disappeared. No Bay field prediction was tested here.

## Decision

Retain the isolated time-step correction for the Bay cost test. Reject this Cartesian bend as a replacement for the analytical pressure model. Test wall geometry and numerical diffusion as separate mechanisms.

## Limitations

All observations were already read. A stepped shoreline and scalar friction can misrepresent a smooth physical bend.

## Reproduction

Using the previously frozen Delft measurements and isolated acoustic kernels, run delft_grid.py build, delft_grid.py 1200 0 32 and delft_grid_score.py. The first six cases were retained for the subsequent complete sweep of all 32.

Compare common physical times. The original mode below the steady-state criterion remains in all tables for visibility. CPU figures use three paired runs of the 0.1 s case.

## Record history

- 2026-12-29 · Registered before inspecting the new numerical results.
- 2026-12-29 · Completed 32 controlled Dutch flume runs. The same explicit timing fix transfers numerically, but the measured transverse pressure test still fails on every grid.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/montezuma-delft-grid-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/montezuma-delft-grid-20261229.json)
