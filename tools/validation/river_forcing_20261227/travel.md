# Can two upstream forecasts recover the flow change at Newberg?

Registered on 27 December 2026 UTC. Use model revision
5d1ece07f7f177b3ca485f0a8d2efd9f9adec423. This is a historical replay.
The [earlier field study](../field_outlook_20261227/flow-memory.md)
already reported the controls. Its ten complete Newberg starts on December
4–13, 2026, their issue dates and initial history hashes are fixed in
[the original receipt](../field_outlook_20261227/trials.json).
The new data are archived National Weather Service forecasts.
Forecast availability and issuance frequencies were checked before this test.

* Verify the exact digest, issue, publication, unit, gauge and observed target
  pairs at USGS 14197900 in the production ledger. Cut off verification at
  06:00 UTC on December 27. Compare with the issued model and its captured
  last reading separately, using identical targets. No competing forecast
  was found at Newberg. Treat NOAA solely as an input.
* Use [archived HML forecasts](https://mesonet.agron.iastate.edu/request/hml.php)
  at Salem and McMinnville. The river geometry puts the two other confluences
  below Newberg. Take the latest single issue at each eligible 1 to 24
  hours before Sturgeon's data origin. Use only forecast discharge (kcfs)
  at six-hour intervals. Require both complete, contiguous curves and no
  missing or ambiguous timestamps. Check dissemination in original bulletins
  where possible. A processed issue with no delivery receipt is a replay
  assumption. Keep that limitation visible. Repeat with a six-hour minimum
  age as a stress test. Never substitute later or measured flow.
* Translate changes to Newberg over 12 hours from Salem and two hours from
  the South Yamhill confluence. These approximate a pulse moving about
  1.25 m/s over 55.2 and 7.8 km respectively on the model centreline.
  No additional tributary travel time is fitted. For each upstream driver,
  evaluate at target minus lag and subtract its value at origin minus lag.
  Interpolate linearly, holding the first or final value outside its span.
  Add both changes to the captured Newberg flow with a zero floor.
  Hold the final change through day 14, report where it starts. If either
  issue is unavailable fall back to the captured last reading throughout.
* Report RMSE in m³/s by elapsed day since publication, and for days 1,
  2–5, 6–10 and 11–14 with the spread across starts. Separate the first
  six dates from the final four. Report pair counts, unavailable inputs
  and any deterioration. These dates overlap and involve a single weather
  sequence. They are not ten independent floods.
* Advance only to an independent, prospective test if both age rules have
  at least three supported starts per split, both beat each control by
  5% or more in days 2–5 and 6–10 on each split, with no band worse than
  either control by more than 5%. Stop after these tests. No tuning or
  live changes. A missing publication, measurement or clock cannot earn
  a win. Preserve every adverse outcome.
