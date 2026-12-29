# One water balance for San Francisco Bay

## What the calculation represents

Each oscillation enters through the western survey cut. Gravity, ground friction and Earth's rotation transmit the oscillation across channels and shallows. Water passing face to face has exactly one discharge per shared opening. Adding all patches cancels the internal transfers. At the eastern edge, a passive continuation can accept tidal energy and return water on the opposite phase. The calculation has no steady freshwater discharge, baroclinic pressure, remotely induced storm surge, soil drainage or wetting and drying.

The [prior shoreline survey](../bay_strait_20261229/shore.md) and [NASA's April 2002 photograph](https://science.nasa.gov/earth/earth-observatory/san-francisco-bay-2474/) give a large-scale check on the islands and the separate branches. Satellite images do not define a channel bed. We use the existing [terrain source and checksums](../scorecard_20261225/second/inputs.json). The assumed 0.969 m above NAVD88 is San Francisco's local approximation to mean sea level. Offsets can vary upstream. Fixed depth must exceed 0.1 m on this grid.

![Connected water and support at survey points](bay.png)

## Terrain and face geometry

The first 60 m survey touched the initial western guard at four points in the northern estuary. The original calculation therefore stopped before any tide solve. See [the diagnosis](geometry.txt) and [revised domain plan](prism-cuts-plan.md). We extended the box 6 km west, 18 km north and 3 km east. Every overlapping pixel and its shoreline flag agree exactly. The revised grid is in EPSG 26910. Only the component connected by shared edges to a seed north of Angel Island is active.

Inside each 600 m square, label every separate connected wet patch before computing its storage. Its surface area C is the number of samples times 3,600 m². Keep the actual summed depth volume separately. Two patches communicate only along touching faces of wet samples. Across each such 60 m edge use the harmonic mean of positive depths times the edge width. Sum these sections A and widths W by patch pair and direction. The inertial distance L is the nominal grid step or half that at the exterior. This captures split waterways without integrating a detailed meander within a single patch. Face alignment and entry length remain approximate near sloping shores.

The [geometry inventory](geometry.json) shows 145 split squares in the main mesh. Its 4,067 patches and the 14,250 patches at 300 m have the same area of 1,132.6464 km² and wet volume of 7.2300 km³. There are 8.136 km² of connected survey samples outside the mapped display water. Requiring both sources leaves 1,124.0208 km². A mask conflict is an uncertainty in location, date and datum. It is insufficient evidence for excavating or closing an individual channel.

At every gauge we record separation to the nearest connected 60 m pixel, local chart depth and any mapped land across the intervening straight segment. All ten stations are within 40 m in the main mesh. Alameda's exact pixel fails the wet check, so we also evaluate a stricter panel excluding it. A patch can be much wider than the separation. The [inlet alternatives](harbor.json) retain one forcing segment. The first throat attempt fails this rule near the arm toward Sausalito. Holding the original open segment convention on both sides would force shelter water directly with the ocean oscillation.

## Equations and checks

Use complex time dependence exp(iωt). The incidence matrix B counts positive discharge q out at one patch and in at the neighboring patch. The diagonal M is L/A. With the velocity speed scale U set to 0.5 m/s and Manning n to 0.020, linear damping r = g n² U / (A/W)^(4/3). These settings are carried over as starting assumptions. [USGS water circulation context](https://pubs.usgs.gov/ds/808/pdf/ds808.pdf#page=12) describes strong spatial variation of Bay tidal velocities. One value of U is deliberately crude.

```text
iω C η + B q = 0
(iω + r) M q + f sqrt(M) R sqrt(M) q = g Bᵀ η + g b − g Z q
```

Here η is surface displacement, b is one metre on the incoming ocean faces and zero elsewhere, f is twice Earth's angular velocity times sin(38°), and R is skew-symmetric. The two velocity components are collocated using the local half-face weights in [the balance code](prism_balance.py). The adjoint maps transverse motion back to faces. Multiplication by a skew-symmetric real operator has zero real power. The exterior impedance Z is zero except on the east faces. For the main open end Z = 1 / (W sqrt(g A/W)). For a closed end remove the faces. For the reflecting alternative, propagate through a 24 km uniform channel to a closed end with the same linear loss. A negative real impedance is inadmissible.

Solve the scaled sparse block system independently at each frequency. Test continuity at every patch and over the domain, momentum on every face and cycle-mean work. Source power must equal local stress dissipation plus exported power. Recompute the residuals after converting to dimensional q and η. Require every normalized residual at most 10⁻⁷. The numerical tests include an analytic damped closed tank, a traveling wave, symmetry on reversing rotation and independent water bodies inside one cell. The [2022 ledger](balance-2022.json) and [2020 ledger](balance-2020.json) retain these checks for each unit response. Multiply unit powers by the squared amplitude scale for a physical forcing.

## From a unit tide to water levels and currents

For each of 56 harmonics, divide the response by the complex surface elevation at San Francisco. Multiply by the coefficient from its historical annual tide fit. The resulting elevation there is exactly the fitted astronomical tide. The Bay does not adjust the fit to the evaluation hours. The physical M2 prism at a section is 2|Q|/ω where Q is the sum of complex volume fluxes across the section, with orientation applied before taking the magnitude. An individual face velocity or an integral of absolute meter speed cannot supply this number. See [historical section profiles](profiles.md).

![Mode amplitude and timing](response.png)

The local current is an area-weighted mean across faces of each orientation, rotated from UTM axes to east and north. It is vertically averaged. The acoustic sensors sample a fixed instrument bin, sometimes close to a bank or pier. We keep the physical velocity separate and test several statistical mappings from prior observations in [the point comparison](comparison.md). No point correction goes back into the water equation. The prefit entrance, point-specific mean corrections, historical satellite imagery and lack of steady discharge all limit the result to these questions.
