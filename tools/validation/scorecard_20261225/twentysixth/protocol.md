# Middle River and Rush Ranch · rules for the second transport test

Start from [the deployed calculation](../twentyfifth/), including the
conservative Railroad Cut split and all three bounded salt starts. Use
the same immutable hydraulic trajectories, DSM2 QUAL series, warm-up,
gauge-to-channel mapping, five-minute dynamics and available observation
snapshots. Keep Middle River, Bacon Island and Second Mallard independent.
No new gauge input or adjustment to a gauge prediction. No extra forcing
during the run. Carry salt with the water and record every starting change.

## Comparison

Develop on 5–10 December 2026. Record the choices before opening new
trial predictions at other starts. Use all matched hours of the previous
archive. The primary set is the first starts on December 11–14 and
20–25. Check later starts on those dates separately. Also check December
15–19 on the December 20 water archive, morning and evening separately.
These overlap, and all were studied previously. Test a change frozen
across dates. This is historical evidence, not an independent season or
a forecast issued in advance.

Keep the original paired readings and last-reading forecast. Pool mean
squared error in one unit, then take the root. Recheck the main results
on hours since both forecasts were published. Report initial, second
and later days separately. Independently account for the net tracer
flux from residual water at zero-volume nodes. Preserve positive finite
channel means, close the unexplained inventory to below 1e-8 of starting
inventory and verify the full water digest before and after every run.

## Decisions

* At Middle River, on primary hours 6–23, recover at least 20% of the
  remaining gap in median range and improve mean-removed RMSE. Use the
  same windows with at least 15 readings as previously. Improve absolute
  RMSE against both current Sturgeon and DSM2. Check that the range and
  centred gains persist on the later starts. Require no material
  reversal on the publication clock or the five intermediate days.
  Check 24–47 and 48–119 separately. No more than 5% harm against
  current Sturgeon at either horizon. Preserve the four-site South
  advantage over DSM2 at 6–23 hours.
* At Rush Ranch, cut pooled salinity RMSE for hours 48–119 by at least
  10% against both the deployed solver and DSM2. Reduce mean fresh bias
  and RMSE for each of days 3, 4 and 5 on the primary starts. Improve
  both gauges independently at long range. Check for reversals on the
  second clock, both time blocks and the three extra sets of starts.
  Keep errors at hours 6–23 and 24–47 within 5% of the current solver.
* At each start group check the other measured conductivity stations
  across all hours (6–119) and in each of the original three windows.
  No deterioration over 5% against the deployed solver. Review narrower
  losses by date and report them. Run each candidate alone. If both
  pass, repeat together and require both sets of checks. Do not promote
  a failing option or select another on those same results.
