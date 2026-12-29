# Can the same currents account for the water and the dye?

A tide reconstruction that respects the water budget removed a large false arrival in August. It was less reliable when asked to recover a missing velocity gauge. These are two different tests of the physical model. Keep the projection for research only.

These [follow-up checks](scope.md) were defined after the first historical comparison, so both dates are development data. For equal support use only the five sites with a surveyed section. This changes the lower boundary and removes one local current in each study. Compare rows within this table. The unadjusted interpolation does not conserve the observed volume changes, although all tracer runs conserve the introduced dye.

## Error against the dye and the omitted current meters

Each half of the table gives an equal-station average error in curve timing and time of the largest dye peak in minutes. The last quantity in each triplet is mean absolute speed error, in m/s, when the current meter is removed in turn at each of five surveyed sections. Smaller values are better. See [August](aug-projection.json) and [September](sep-projection.json) for individual stations and placement tests.

|Method|Aug curve|Aug peak|Aug current|Sep curve|Sep peak|Sep current|
|---|---:|---:|---:|---:|---:|---:|
|Interpolate raw meters|184|223|0.099|54|96|0.153|
|Account for depth and location|128|54|0.080|38|33|0.113|
|Use the Renton velocity ratio everywhere|93|37|0.099|25|89|0.153|
|Use depth and cap the unadjusted ratio at one before residual scaling|86|30|0.088|27|20|0.134|
|Measured upper boundary and fixed survey volumes|59|118|0.146|36|21|0.177|
|Project raw velocities onto water balance|56|13|0.138|24|17|0.185|
|Project depth-adjusted velocities|47|17|0.128|26|18|0.178|
|Project with a Renton-derived depth exponent|44|18|0.127|26|19|0.177|

All of the projection rows with variable volumes in this table captured three distinct arrivals at Cherry Street in August and two in September. The measured upper boundary with fixed volumes missed one per tide. The August raw-meter case put a prominent early signal at East Marginal at 17:45, well before the measured rise. The projected depth case had only one prominent peak at about 03:45 on August 4, roughly 22 minutes later than measured.

In September the depth projection missed the tiny East Marginal increase. With that station included, the nominal seven-site error of about 26 minutes increases to about 82 minutes. This is much worse than the eight-site unadjusted reference of 50 minutes. The increase is about three pixels high and might not be reliably measurable. A full-interval penalty for a missing signal here is intentionally strict. Both versions of the score are needed to see how much the outcome depends on this record.

## What changed inside the model?

At the five section nodes, let x contain all measured segment volumes and section discharges in chronological order. Matrix H computes the discrepancy between successive volumes and the water added through the two ends in that time bin. D is diagonal and contains squared uncertainty scales from the [second study protocol](scope.md). The corrected field is

```text
x_corrected = x − D Hᵀ (H D Hᵀ)⁻¹ H x
```

The implementation solves the sparse linear system. There is no dye term in the calculation. It requires changing measured or inferred volumes as well as currents. Each corrected volume is represented by a smooth interior change in area, zero at surveyed endpoints, and the current at each intervening face follows from the local change in water volume. The projection ends at East Marginal. Downstream of that point the last section and flow are extended for transport only.

For the nominal depth projection a segment volume changed by as much as 22.4% in August and 29.5% in September. These are substantial adjustments. The Renton-only best fit of the depth power was about 0.873. Changing the depth exponent from two-thirds to that value moved August curve error from 47 to 44 minutes. Halving cell length gave 47 and 44 minutes again. That is a repeatability check on the discretization, separate from whether the new geometry is right.

Halving the relative speed uncertainty forced projected speeds over 1.8 m/s on each date. The 1.5 m/s physical screen stopped both dye trials. Holding the volume much closer to its survey estimate let the August projection match only two of three arrivals, and one of two in September. The failure is not explained by cell length.

In the missing-meter check, time bins outside a direct record initially used the river inflow with a broad prior. This sacrifices the spatial information in the other current readings. The [pressure and current follow-up](tide.md) asks whether the moving tide can supply better information.
