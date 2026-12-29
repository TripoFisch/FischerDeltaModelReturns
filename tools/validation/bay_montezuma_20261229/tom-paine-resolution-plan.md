# Is the Tom Paine salt sensor inside an unresolved transport cell?

December 29 2026 after the [measurement study](tp-operators-summary.json).
Changing the observation alone improved three of five starts,
lowered the average and failed eighteen lead-band checks. The first
cell is 196.596 m long. The gauge projects to 19.77 m from the head
of 185 and the point in the archive to 53.95 m. Reconstructing the
value with a mixed terminal node can therefore change a large part
of the signal. This experiment asks whether a finer finite-volume
transport calculation sees the same difference.

## Frozen quantitative test

Use only the same native historical water histories, forcing, warm-up,
thresholds, mixing length, operating history, conductance source
concentrations and prelaunch rule as in the [identity comparison](chadbourne-identify-plan.md).
No hidden post-launch water, protected studies, sensor replacement
or score-based adjustment. Keep each 300-second water exchange, all
other channels' transport resolutions, gate operation, node numbering
and original reporting clocks. Validate a separate unrefined replay
against the original arrays, including all overlapping stations.
Accept no deviation over 0.00001 µS/cm on the control. Transfer
initial tracer mass exactly by dividing the original cells into
equal-volume daughters. Preserve concentrations, channel mass to
10⁻¹² relative, pool and reservoir states and prescribed fluxes.
Report intermediate mass at the warm-up and issue and conservation
to one part per million, finite nonnegative states, peak substeps
and runtime. Stop on such a failure. Do not raise the solver's
internal substep limit. Track exposure to that limit and local
Courant number separately.

* Repeat at twice and five times the original resolution on 185 only,
  giving first-cell lengths 98.30 and 39.32 m. The fivefold grid
  places its first cell center about 19.66 m from the upstream end.
  Keep the position fixed independently of the new cell centers.
* Add tenfold where consistent with mass, feasible runtime and
  early numerical behavior. Compare the two finer grids at the
  physical point, the unchanged reporting position and first-cell
  mean. Report ±10 m and ±50 m projected position tests on those
  same grids. Do not choose station location to minimize error.
* Start with October 3 and the November 2 counterexample. Carry
  the two alternatives to August 19 if numerically sound. If at
  least two launches improve in either fixed physical or unchanged
  observation, complete all six development dates, retaining
  missing TPP measurements explicitly. Use September 3 and October 18
  as separate challenges and count each date once.

Use the measurement study's 24-point rule, 14-day and five-day
windows, held-reading and outlier, scaling and clock sensitivity,
four-of-five and no >5% harmonic or lead-band guards where available.
Report the 233 regional station-starts where all six are available.
Exclude field skill claims without robust location, temporal and
spatial behavior, conservation and head-to-head checks. Require
less than 5% change in whole-window point RMSE on the last tested
refinement on every supported date to call the measurement converged.
The archive has no direct DSM2 qualification point at TPP. Full
network hydraulic responses and forecast promotion are beyond this
fixed-water diagnostic. No live changes.
