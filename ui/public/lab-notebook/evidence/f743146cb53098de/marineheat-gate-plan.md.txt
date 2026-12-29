# Can a tidal excursion from the Golden Gate separate ocean-influenced gauges from inland water?

Can a physically traceable exposure to coastal exchange moderate the excessive spring heating seen at the San Francisco pier?

## Design

Use the previous mesh solver on all three grids and geometric domain definitions. Start at edges crossing the earlier Golden Gate transect, 544200 m easting in UTM zone 10 near the Golden Gate, and follow connected ocean water. Set a 12.420601 h tide with San Francisco amplitude 0.60 m. Evaluate 0.30 and 0.90 m separately, without observing the later measured tide. Preserve the native friction, rotation and surface pressure solver. Check its continuity, momentum and power. Keep no path for a thermometer in a hole or on dry land.

Each edge has length divided by its positive half-cycle excursion 2 times speed amplitude divided by angular frequency. Calculate the projected current amplitude along that edge from the actual complex nodal current. Use the least-cost sequence of wet edges to each gauge, report its physical length, excursion cost and the cumulative phase-independent lower bound. Check using speed norm instead of along-edge amplitude and compare with minimizing length alone. The true tides do not necessarily permit simultaneous transport along this path.

Use the resulting exponential weight exp(−cost) in the full-grid 0.60 m case to add a replacement rate of that fraction per half tide to the previous three-day rate. Use the same 168-hour external temperature memory. Where the mesh has no support, leave the prior prediction unchanged and report the absence. Alternatives use an external temperature held at its launch value, a prior fortnight average, or the original exchange rate with only inferred depth changing. Evaluate the direct combination of the effective-depth and excursion hypotheses independently. Do not substitute observations from the other station.

## Evidence and decision

Require improvement for the exposed pier family in the prior two-season comparison and the reserved summer, with no station or late-lead degradation over 0.1°C. Preserve every startup and thermal-exposure check. A large grid sensitivity precludes choosing a rate. Require all fitted temperature terms to depend only on prior data, and unchanged estimates for unavailable branches.

## Calendar and protection

Research-only Sturgeon 2.1.3 tests on the user-designated Proxmox guest, one CPU and 3 GiB. No release or model changes. Use only 2016 and 2017 at the four previously named stations. No 2025, C97, interior protected dates or new USGS calls. The November and March water outcomes and July slough controls were already studied. Score all controls and alternatives from the same archived GEFS retrospective product, never measured future air. Keep any first-use pier measurements for July sealed through script freeze and a prior comparison on both transitional seasons. July pier outcomes may test seasonal transfer, not operational forecast performance.

## Limits

The excursion measure is an idealized exposure proxy. It ignores causal variation of phase along a route. It cannot establish an advective water age, actual inflow through a specified channel or coastal source temperature.
