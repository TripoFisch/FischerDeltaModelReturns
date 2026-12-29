# Does salt really mix as fast as momentum?

The signed momentum rule barely operates if most of the salt difference decays in a single observation interval. Does stable-water scalar diffusivity recover useful layering?

## Design

Use instantaneous adjacent lower-gradient pressure, the measured mean and sampled thickness. Hold the signed momentum law fixed, including the friction history. Treat vertical salt as a forced moment with exact constant-source integration over the step. Compare to the previous split update that first adds the complete strain and then diffuses it. Test the difference with 900, 300 and 60 second internal intervals. Use right-endpoint constant observed forcing and no state across missing rows.

Compute the bulk Richardson number with half-depth separation, velocity difference twice simulated half-shear and predicted vertical conductivity difference only. Test the Pacanowski–Philander (1981) scalar form, ν=0.01/(1+5Ri)²+0.0001 and K=ν/(1+5Ri)+0.00001 in m²/s. Compare a related local scheme using H w/15 for the neutral viscosity. The separate energy control limits the upward density transport to 20% of bed dissipation u*³/H. Report background-only diffusion and the sign-reversed gate as sensitivity checks. No constants fit to the gauges.

Preserve the same sampled depth and common station masks. Include the sensor-height and pressure-depth sensitivity at Bay Point. Bound the local vertical jump to nonnegative layer concentrations, tally projections, verify horizontal sign reversal and exact preservation of the column average.

## Evidence and decision

Rank velocity, paired vertical conductivity error, flood and ebb timing, and correct opposing samples. Retain the time refinement check even when adverse. Require robust performance across the three Bay Point second halves and no material CM31 or Toland regressions before selecting any portable mechanism.

## Calendar and protection

Source 419b6536f7ec3e92729cb34c844d877c11405913. Days 1–28 UTC in August 2021, January 2022 and August 2022 only. Two preceding days of conductivity allowed. No new queries, no 2023 or May, June or September 2022 measurements, protected salinity, gate tests, forecast or deployment. These are known retrospective campaigns.

## Limits

Pacanowski and Philander proposed a tropical ocean parameterization. The estuary and a two-layer bulk Richardson estimate are a transfer experiment. Conductivity is only a proxy for density. A local anomaly budget lacks horizontal transport of existing stratification.
