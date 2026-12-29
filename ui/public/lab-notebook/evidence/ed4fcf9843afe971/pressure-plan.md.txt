# Is the eastern entrance actually a uniform ramp?

Registered on 29 December 2026 UTC. The previous six-date replay
put DBI 304.65 m down a 614.33 m eastern approach and 57.57 m
from the chosen centerline. DBD is in a distant western finger. The
two-basin variants improved western centered stage but worsened
the eastern projected value. Keep that contrary evidence visible.
The station is not observed on an exact model cross-section.

## Fixed support and source

Use the earlier public Discovery Bay support tables from
bay_montezuma_20261229. Check their listed hashes before reading
new results. Keep the 2026 August 19, September 3, October 3,
October 18, November 2 and November 19 development windows, with
first five days and week two separately. The final start lasts
332 hours. No holdouts or protected periods. These are existing
conditional replays and sample masks. Use base, branchdrytotal
and branchmobiletotal in discovery-complete-gauges and rline from
discovery-inertia-full-gauges. Verify all prior centered errors
at the archived support and verify the common baseline across
the two archives. Do not reconstruct observations at new times.
This is an observation-operator challenge using retained summaries.
It does not rerun a time history or change flow or salt.

## Three physical alternatives

The old operator linearly interpolated by distance. Keep the station
fixed. Use fractional head loss along mapped sections, with the
same law for every model. Inspect the 1 m water-level survey first.
Stress all five traces and 0.5, 1 and 1.5 m levels without selecting
a winner. Keep unsupported segments explicit and never treat a
missing depth as surveyed. Use only positive supported sections,
require at least five per trace. Interpolate area A and width B
linearly through gaps, carrying the closest valid measurement
to each unsampled endpoint. Integrate at 2 m spacing or finer.
Repeat the nominal center run at half spacing and under nearest
section assignment. Reject a claim of surveyed hydraulics when
coverage is incomplete. Report ±50 m along-channel displacement.

For unit discharge, compare the following positive head gradients.

- Local acceleration gives a gradient proportional to 1/A.
- Quadratic resistance gives 1/(A² R^(4/3)), with R estimated
  as A divided by B plus twice mean depth. Assume uniform roughness.
- A blind arm can take water into storage throughout its length.
  Assume storage proportional to width. Weight the last friction
  law by the square of the remaining fraction of integrated width.
  This limiting case tests drainage into a distributed pool.
  No real local discharge profile is claimed.

The oceanward end has weight zero. Divide cumulative resistance at
the fixed gauge by that over the full approach. For each fixed
support, squared centered stage error varies exactly quadratically
in interpolation weight with unchanged sample times. Use archived
values at outside, profile and inside to recover the curve and
validate the two omitted positions independently to 0.000001 ft.
Use DBI, DBD and their difference separately and the same check
on hourly subsampling. No curve minimization. Compare mean per-date
errors and the count over 5% worse than the matched original.
Require reductions at both gauges and in their difference on
at least four dates, no >5% lead losses, direction consistent at
both resolutions and under the location and profile alternatives,
and no penalty on the independent regional conductivity checks.
Report every failure. Do not use a sensor location as a fit parameter
or recommend any operational switch.
