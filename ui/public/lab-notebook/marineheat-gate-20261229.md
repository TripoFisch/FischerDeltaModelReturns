# Can a tidal excursion from the Golden Gate separate ocean-influenced gauges from inland water?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/marineheat-gate-20261229.html) · Water temperature on a marine edge · 2026-12-29 · completed

A tidal route from the Golden Gate explained much of the summer pier error. It hurt earlier Alameda estimates.

## Question

Can a physically traceable exposure to coastal exchange moderate the excessive spring heating seen at the San Francisco pier?

## Method

Use the previous mesh solver on all three grids and geometric domain definitions. Start at edges crossing the earlier Golden Gate transect, 544200 m easting in UTM zone 10 near the Golden Gate, and follow connected ocean water. Set a 12.420601 h tide with San Francisco amplitude 0.60 m. Evaluate 0.30 and 0.90 m separately, without observing the later measured tide. Preserve the native friction, rotation and surface pressure solver. Check its continuity, momentum and power. Keep no path for a thermometer in a hole or on dry land.

Each edge has length divided by its positive half-cycle excursion 2 times speed amplitude divided by angular frequency. Calculate the projected current amplitude along that edge from the actual complex nodal current. Use the least-cost sequence of wet edges to each gauge, report its physical length, excursion cost and the cumulative phase-independent lower bound. Check using speed norm instead of along-edge amplitude and compare with minimizing length alone. The true tides do not necessarily permit simultaneous transport along this path.

Use the resulting exponential weight exp(−cost) in the full-grid 0.60 m case to add a replacement rate of that fraction per half tide to the previous three-day rate. Use the same 168-hour external temperature memory. Where the mesh has no support, leave the prior prediction unchanged and report the absence. Alternatives use an external temperature held at its launch value, a prior fortnight average, or the original exchange rate with only inferred depth changing. Evaluate the direct combination of the effective-depth and excursion hypotheses independently. Do not substitute observations from the other station.

## Measured

Require improvement for the exposed pier family in the prior two-season comparison and the reserved summer, with no station or late-lead degradation over 0.1°C. Preserve every startup and thermal-exposure check. A large grid sensitivity precludes choosing a rate. Require all fitted temperature terms to depend only on prior data, and unchanged estimates for unavailable branches.

## Results

The full-grid tide gave San Francisco a 3.31 km route of excursion cost 0.346. Alameda had 19.48 km and cost 1.873. Neither slough gauge lay on the active mesh.

Compared to slow exchange the route improved all eight July pier cases and only two of eight earlier ones. The 15 November 2016 Alameda launch lost 0.588°C overall and 1.018°C in week two.

July pier RMSE fell from 1.877 to 0.700°C. Holding the exterior at its prior mean gave 0.687°C. The direct depth and exchange combination reached 0.630°C but increased the earlier pier error from 0.990 to 1.099°C.

## Physics

The calculation uses a rotating tide on connected wet edges. Its ideal half-cycle excursions ignore the order of local flow reversals.

## Prediction

The idealised exposure improves the dominant summer error but misses the stronger summer control and several early events.

## Decision

Retain the route as a candidate exposure measure. Look for actual marine source temperatures and phase-resolved transport before choosing an exchange rate.

## Limitations

The excursion measure is an idealized exposure proxy. It ignores causal variation of phase along a route. It cannot establish an advective water age, actual inflow through a specified channel or coastal source temperature.

A station hindcast cannot authorize an operational change. No deployment.

## Reproduction

Run quickcheck.py for the compact numerical audit, then use the linked replay guide for the complete computation. The input index distinguishes historical publications, station files and code identities.

## Record history

- 2026-12-29 · Registered hypotheses, calendar and acceptance rules before the calculation.
- 2026-12-29 · Retain the route as a candidate exposure measure. Look for actual marine source temperatures and phase-resolved transport before choosing an exchange rate.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/marineheat-gate-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/marineheat-gate-20261229.json)
