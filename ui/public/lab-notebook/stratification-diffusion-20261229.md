# Does salt really mix as fast as momentum?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/stratification-diffusion-20261229.html) · Bay and coastal interfaces · 2026-12-29 · completed

Allowing denser water to mix salt more slowly recovered part of the contrast, with a severe accumulation problem elsewhere.

## Question

The signed momentum rule barely operates if most of the salt difference decays in a single observation interval. Does stable-water scalar diffusivity recover useful layering?

## Method

Use instantaneous adjacent lower-gradient pressure, the measured mean and sampled thickness. Hold the signed momentum law fixed, including the friction history. Treat vertical salt as a forced moment with exact constant-source integration over the step. Compare to the previous split update that first adds the complete strain and then diffuses it. Test the difference with 900, 300 and 60 second internal intervals. Use right-endpoint constant observed forcing and no state across missing rows.

Compute the bulk Richardson number with half-depth separation, velocity difference twice simulated half-shear and predicted vertical conductivity difference only. Test the Pacanowski–Philander (1981) scalar form, ν=0.01/(1+5Ri)²+0.0001 and K=ν/(1+5Ri)+0.00001 in m²/s. Compare a related local scheme using H w/15 for the neutral viscosity. The separate energy control limits the upward density transport to 20% of bed dissipation u*³/H. Report background-only diffusion and the sign-reversed gate as sensitivity checks. No constants fit to the gauges.

Preserve the same sampled depth and common station masks. Include the sensor-height and pressure-depth sensitivity at Bay Point. Bound the local vertical jump to nonnegative layer concentrations, tally projections, verify horizontal sign reversal and exact preservation of the column average.

## Measured

Rank velocity, paired vertical conductivity error, flood and ebb timing, and correct opposing samples. Retain the time refinement check even when adverse. Require robust performance across the three Bay Point second halves and no material CM31 or Toland regressions before selecting any portable mechanism.

## Results

At 300 seconds ordinary exact integration produced 16 µS/cm at Bay Point. Richardson-limited scalar diffusion gave 372 and the dissipation cap 39. Refining Richardson diffusion to 60 seconds gave 381.

The Richardson trial cut vertical RMS error from 2,821 to 2,556 µS/cm. The pressure version improved velocity but raised salt error to 3,464. At CM31 the sampled version accumulated 21,677 µS/cm in August without an identified upper sensor.

The constant-source solution, uniform tracer and coordinate reversals passed.

## Physics

Weak mixing alone does not represent the supply or export of a salt layer.

## Prediction

The chemistry gain depends on geometry. The open-memory concentration drift prevents adoption.

## Decision

Test finite replacement and resolve multiple depths.

## Limitations

Pacanowski and Philander proposed a tropical ocean parameterization. The estuary and a two-layer bulk Richardson estimate are a transfer experiment. Conductivity is only a proxy for density. A local anomaly budget lacks horizontal transport of existing stratification.

A station hindcast cannot authorize an operational change. No deployment.

## Reproduction

Run quickcheck.py for the compact numerical audit, then use the linked replay guide for the complete computation. The input index records public sources and quality constraints. The guide distinguishes the commands that use public evidence alone.

## Record history

- 2026-12-29 · Registered hypotheses, calendar and acceptance rules before the calculation.
- 2026-12-29 · Test finite replacement and resolve multiple depths.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/stratification-diffusion-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/stratification-diffusion-20261229.json)
