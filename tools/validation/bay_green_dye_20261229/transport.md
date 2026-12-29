# Transport and numerical controls

The [transport harness](gd_transport.py) isolates transport under measured currents. It calls the previous study's [native dispersion comparison](../bay_fischer_lab_20261229/fc_model.py) for the Sturgeon river coefficient and for the large-time limit of parabolic shear with Deng transverse exchange. It also reuses the resolved [Renton isovel estimate](../bay_fischer_lab_20261229/fc_trace.py). It is a research finite-volume calculation, separate from the operational parcel integrator.

## Conservation

Let m be dye mass per metre, U signed speed and A wetted area. The total signed downstream flux is

```text
F = U m − A K ∂(m / A) / ∂x
∂m / ∂t = −∂F / ∂x + exchange
```

A section with a wider, deeper water column can show less dye concentration at the same linear mass density. Incoming tracer has total mass one. Keep upstream returns and downstream exits separately. Material that exits does not reenter. The modeled reach continues another 6.3 km beyond Boeing as a buffer. A numerical face nearest the site measures downstream balance over the two-minute bin. The average of the adjacent cell amounts before and after each bin, divided by cell length and face area, gives that bin's concentration estimate.

The baseline flux uses the upwind donor plus a minmod-limited half-slope on mass and a centered concentration difference for dispersion. A second-order, two-stage Runge–Kutta update uses both stage fluxes for accounting. In the branch with two paths, half steps of analytic exchange bracket the conservative motion. A substep bound includes fastest local path speed, dispersion and the largest ratio between the face area and either adjacent cell area. Velocity and area are held at two-minute averages for those substeps. The temporal sensitivity halves the bound while retaining the same measurement bins. A first-order donor comparison removes slopes. Areas are interpolated in space between measured sections. Conditional calibration and endpoint assumptions are documented in [methods](methods.md).

## Section and storage experiments

The two branches have constant fractions 1 − f and f. The initial split is proportional to their discharge fractions. In each time increment Δt, add to the slow mass

```text
(f × total mass − slow mass) (1 − exp(−Δt / τ))
```

and subtract that amount from the fast mass. A separate test injects the entire pulse in the faster path. The two velocities have the prescribed mean and the measured Renton profile's relative variance. Define slow as less than 80% of mean low-water speed. For a rectangular two-state process at the measured Renton speed, set its relaxation time τ to the integral estimate of longitudinal spreading divided by velocity variance. This recovers that shear contribution in the long-time limit. Include bed spreading in each moving path. The relationship need not hold at slack or during rapid reversal. Testing half and double exchange time reveals sensitivity. Compare both path-specific samples at Cherry.

A second alternative uses an immobile water fraction, with an accelerated core preserving the same flow. The August aerial evidence and p. 169 show lagging pockets and water along the bank. On August 17 at 11:20 the main Renton reading was 13 parts per billion, and a pocket upstream was 130. These are different places. Figure 53 on p. 173 shows a submerged bar near Cherry, with different timing on the sheltered and exposed paths. The upstream obstacle does not give either the volume of storage or an exchange coefficient.

The bank sensitivity uses two four-foot margins divided by the Renton survey width of 72.5 ft, and 30 minutes as the relaxation time. The wake sensitivity uses a ten-foot obstruction divided by an estimated 118 ft full span and 90 minutes. These fractions are **scenarios**, applied throughout a reach to stress the mechanism. They are not measured volumes and exaggerate a single bar's extent. Both retain ordinary dispersion. Resolving lateral shear explicitly can instead avoid double counting steady spreading.

## Numerical spread

The [synthetic calculations](synthetic.json) introduce one pulse over two minutes, carry it at 0.36 m/s for three hours, and repeat with the speed reversing after two hours. Use zero or 6 m²/s physical dispersion. A free-space comparison would give displacement from the pulse's midpoint, and squared width equal to 2 K times age plus the variance due to the finite pulse. The source face here prevents outward diffusive flux. The free-space comparison consequently includes source treatment and open-end effects as well as truncation error. Its apparent extra spreading cannot be subtracted from a river calibration.

Compare 15, 30 and 60 m grids, and the corresponding synthetic signed volumes at a gate 1,900 m downstream. In a reversal, a particle can pass a gate twice. A local maximum near slack may also occur without substantial net crossing. Separate mass, the number of prominent peaks and the normalized fraction of observed exposure in a window. The conditional curve distance in [the score protocol](design.md) has units of minutes, with uncertainties from time sampling, placement and signal level in addition to numerical sensitivity.
