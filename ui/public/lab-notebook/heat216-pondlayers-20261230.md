# Can daytime pool stratification explain the trade-off between inland warming and western cooling?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/heat216-pondlayers-20261230.html) · Bay-Delta water temperature · 2026-12-30 · completed

A warmer surface layer changes how much heat the pools lose but does not repair channel temperatures.

## Question

Can finite thermal mixing within the storage pools improve temperature levels and changes by modifying the surface energy flux while keeping every hydraulic exchange unchanged?

## Method

A warm upper layer loses more heat to the air than a uniform water column at the same inventory. This feedback need not follow channel travel time. Keep water and total heat in the existing hydraulic pools. Reconstruct the surface temperature from a conserved pair of equal and opposite layer heat anomalies. Incoming flow carries the simulated incoming heat and exports sample both layers proportionally. Mix any adverse freshwater density gradient immediately, leave the outlet mixed, and never let a shallow pool expose a lower layer of negative volume.

## Measured

Pair exact quarter-hour temperature measurements from six Delta sites on seven historical development starts, August through November 2026. Compare the leading previous point method, the simulated channels and holding on the same observations.

## Results

Registered before comparing these estimates.

With a one-metre layer and a mixing time of one semidiurnal tide the average channel error rose from 0.81555 to 0.83120°C and point error rose from 0.54180 to 0.54195°C. The mixed pool calculation without layers scored 0.82451 and 0.54262°C respectively. The layered result still beats holding at 0.84688°C.

The inland error worsened by 0.02630°C and the western by 0.00742°C. All six sites lost at channel level. Daily-change error improved from 0.25123 to 0.24979°C, but second-week performance failed the safeguard.

The primary test computed 72,538 overturns among 176,032 pool steps with two active layers and reached a 2.72°C instantaneous contrast. With convective overturn alone, peak contrast was 3.63°C and channel error 0.83559°C. A two-metre upper layer reached 1.41°C and 0.82634°C.

## Physics

Equal and opposite heat anomalies leave the stored bulk heat unchanged until the atmosphere reacts to the reconstructed surface. All three water and energy checks closed. These are simulated contrasts, with neither salinity stratification nor preferential outlet depth measured.

## Prediction

Slightly better daily changes do not outweigh a loss in channel temperature level at every earlier site.

## Decision

Reject the layered surface calculation as a universal improvement. Any further test needs bed, outlet depth or observed vertical-temperature support.

## Limitations

No independent season, timely water observation receipts, instrument calibration error bounds or timing-matched competitor forecast. Keep every protected period closed.

The pressure and velocity fields remain mixed. A thermal inversion in freshwater does not establish convective overturn in brackish water. Tidal mixing here is a time-scale test, not a measured rate.

## Reproduction

Run python -IB tools/validation/heat216_residence_20261230/audit_residence.py from the repository root to recheck the paired evidence. The reconstruction guide lists the earlier archive dependencies and replay commands.

## Record history

- 2026-12-30 · Registered the study before evaluating its new estimates at 2026-12-30T16:39:25.140340+00:00.
- 2026-12-30 · Reject the layered surface calculation as a universal improvement. Any further test needs bed, outlet depth or observed vertical-temperature support. Recorded at 2026-12-30T16:47:48.937632+00:00.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/heat216-pondlayers-20261230.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/heat216-pondlayers-20261230.json)
