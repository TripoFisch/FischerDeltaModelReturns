# Can we keep the entire shoreline on a smaller Bay grid?

**Yes for the grid, with important limits on what its water represents.** We kept every edge of the connected January 2021 NOAA mesh and reduced 53,626 vertices to 13,998. Integrating depths across overlapping triangles retained the original water volume. The existing 8,429-vertex shortcut omitted 6.99 km² and added 7.76 km² relative to that grid.

A more faithful shoreline alone did little for measured tides. The 2024 average over five stations **worsened from 15.63 to 15.95 cm**. Accounting for local bottom friction from eight tides on the new grid brought it down to **14.38 cm**. Separate estimates fitted at the stations were still closer, with 7.23 cm error.

## Geometry and real water

- [How the edge and volume checks work](geography.md) includes two failed point searches and a test of the full projected coastline. Both failed searches had the correct triangle just outside a limit of twelve.
- [Three aerial checks](air.md) show a pond with apparent berms, a distinct bend missing from the Bay mesh and a vegetated island treated as open water. Keep their physical interpretations separate.
- [The current and tide tables](stations.md) preserve results for every measurement location, both instrument depths when available, lead bands, station estimates and the published comparison.
- [Reproduce the calculations](reproduce.md), [inspect source identities](sources.json) and [check the compact evidence](checks.txt).

## Where the change in friction comes from

Our [unstructured pressure balance](../bay_fvcom_20261229/native_wave.py) calculates two horizontal velocities in each triangle. It represents tidal frequency, pressure, bottom resistance and Earth's rotation. Every solve independently checks the signed water and energy balances.

We [estimated local friction](shift.py) by equating the work of quadratic and linear resistance over an earlier tide. The effective speed is the mean of speed cubed divided by mean squared speed. A still parcel gets zero. The estimate uses the magnitude of the vector, so rotating and back-and-forth flow can have different losses. The roughness coefficient is unchanged.

We compared the principal lunar tide alone with eight constituents, M2, N2, S2, K2, K1, O1, P1 and Q1. Each pass updates half the change and solves again. The [2022 training tide](trial-2022-sleevee.json) converged in ten passes on the shore-ring grid. Its effective speed varied from 0.002 to 1.72 m/s, with a median of 0.227 m/s. This is a coefficient in the drag law. It is distinct from a local meter measurement. Every final forecast reconstruction retained all 56 fitted tide terms.

For that training year, computing the 56-term fixed-drag solution on the full geometry took about 39 s on one core. The ring with its volume retained took about 6 s, or about 20 s with the iterative compound drag included. These are individual run times, excluding construction, atmospheric physics and scoring.

## Decision

Keep the exact containment fallback, pressure grid and energy-equivalent calculation for research. Do not change the public solver or scorecard. The new geometry and variable drag passed the stage comparison against the previous triangular calculation in all three years. Only four out of ten meter records met the current rule. A 2023 average improvement over the NOAA harmonic tide hid large upstream errors. These are simulated historical launches in familiar periods.

## Registered studies

- [Could a perfectly wet triangle still be reported missing?](rims-locations-plan.md)
- [Can the Bay grid retain every surveyed shoreline segment with fewer interior vertices?](rims-edges-plan.md)
- [Do narrow channels retain the right water after coarsening?](rims-volume-plan.md)
- [How much does the exact water footprint change a 14-day tide replay?](rims-elevation-plan.md)
- [Do small passages and island edges change tidal current direction?](rims-velocity-plan.md)
- [Can the tide itself set the right drag in the Bay channels?](rims-friction-plan.md)
- [How much Bay water disagrees with the independent shoreline?](rims-islands-plan.md)
- [Which missing water actually connects to the Bay inside the gate?](rims-connected-plan.md)
- [Do the three largest shoreline conflicts resemble open water in aerial imagery?](rims-air-plan.md)
