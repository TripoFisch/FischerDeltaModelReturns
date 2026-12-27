# Can an inlet tide close the last three salt gaps?

**Hold all three trials.** The short-range tide beat DSM2 at all 31 salt
series on the two main sets of starts. Only 11 of those 31 primary wins
exceeded 5%. It then made Grizzly Bay 16.36% worse than the released
Sturgeon solver on the small later comparison. Keep the [released
branch and marsh solver](../twentyeighth/). This is research on historical
forecasts. The scorecard for the map still belongs to the released solver.

## What changed

The archived Martinez input becomes a constant 25-hour mean. That leaves
the channels to recreate the tide in conductivity without any tidal
variation in the water entering at the western edge. These trials change
one boundary before transport. None changes a station output, water
velocity, sea level, geometry or salt at the starting instant.

* **Tide** uses the previous six days of conductivity before the archive
  goes flat. Fit it to simulated flow and accumulated tidal displacement
  at channel 441. Centre the change on the previous inward-flow-weighted
  mean and shrink it by the fraction of variance explained by the fit.
  This centres on historical inflow. It does not constrain net exchange
  over future tides.
* **Trend** also carries forward the slope of the last three tidal-day
  means, allowing at most one day of change, with a 25-hour decay time.
  The difference between December 11–14 and 20–25 motivated this trial.
* **Short** reduces the whole perturbation by a factor of e each 25
  forecast hours. This tests whether carrying the same correction through
  subsequent tides causes the Hunter Cut penalty.

All three clip the input to the range previously measured. The water
trajectory is known at forecast time. No verification measurement is
passed into the fit. Hold dates belong to the archived inputs, a
limitation when those inputs predate a start by several days.
Do not switch an operational inlet based on this experiment alone.

## Results against the same observations

Each cell below counts lower unrounded root mean square error than DSM2,
one vote per series. Differences under 5% can change a vote.

| Starts | Pairs | Released | Tide | Trend | Short |
|---|---:|---:|---:|---:|---:|
| Dec 11–14 and 20–25, first | 23,192 | 28 | 30 | 31 | 31 |
| Same dates, other starts | 19,570 | 29 | 30 | 31 | 31 |
| Four Dec 26 starts, later observations | 506 | 23 | 24 | 23 | 24 |

Primary error in µS/cm, 6–119 hours ahead. Lower is better.

| Station | DSM2 | Released | Tide | Trend | Short |
|---|---:|---:|---:|---:|---:|
| Grizzly Bay | 2,248.52 | 2,264.51 | 2,334.95 | 2,228.25 | 2,231.59 |
| Martinez | 3,862.49 | 3,863.07 | 3,103.24 | 2,850.98 | 3,530.08 |
| Port Chicago | 3,313.05 | 3,313.11 | 2,775.79 | 2,954.75 | 3,163.74 |
| Hunter Cut | 3,500.62 | 2,415.42 | 2,547.40 | 2,481.65 | 2,443.62 |

The median error relative to DSM2 falls from 0.97143 to 0.95772 with
the short experiment. All four approaches beat a constant last reading
in just 6 of the 24 primary comparisons where one was available.

* The first trial increased individual lead-window errors up to 19.44%
  on the repeat. The second cost Hunter Cut 6.87% and 9.74% at 48–119 h.
  The third kept the worst increase to 2.39% and 2.91% on those sets.
* Four other starts share only 142 distinct later readings, insufficient
  to confirm a general win. Grizzly Bay rose from 219.17 to 255.02 µS/cm
  against 189.25 for DSM2. Port Chicago rose from 1,698.90 to 1,750.13.
  Martinez fell from 9,808.73 to 6,837.15. The 5% harm limit still applies.
* The two sets of Dec 15–19 starts and the first Dec 20 start precede
  the corresponding archived hold. The algorithm leaves those cases
  unchanged. The two Dec 15–19 groups are omitted from the new file.
  They remain 29 and 27 wins. The early Dec 20 start stays in its original
  comparison. The experiments share dates and readings. Later trials were
  designed with knowledge of earlier results, including the follow-up.

## Reproduce the checks

Run `python audit.py` in this directory with the standard library.
Use `python audit.py --csv scores.csv` for every station, lead band and
candidate. The audit verifies all 42,762 original rows against the prior
release, the publication cutoff, positive concentrations, the later 506
pairs and the transport budgets. The largest unexplained residual is below
1.8 × 10⁻¹² of starting inventory. The four numbers per run in
`budgets.json` are pre-analysis inventory, change, inventory after analysis
and unexplained residual after independent junction accounting.

For the Linux solver replay use the original [input cases and
ledger](../twentyfourth/) and the repository's `python` on `PYTHONPATH`.
Run `python reproduce.py REGION CASE LEDGER NEW_WORK` once for each case.
Use fresh private work directories. The resulting NumPy arrays contain
each channel's conductivity in model order, with the first row one hour
ahead. The station columns in `paired.csv.gz` use the same channel IDs
and two conductivity-to-salinity conversions as [the main
comparison](../twentyeighth/pair.py). The historical transition indices
are 2,208 and 1,932 at five-minute resolution. All 60 boundary sequences
matched the research implementation exactly. A complete five-day and
one-day rerun matched all 553 channel columns exactly.

## First prospective forecast

The [locked issue](forecast-20261227T0400Z.zip) contains 120 values per
series from the Dec 27 04:00 UTC run. Its last forecast was computed at
04:29:03 and the comparison was frozen at 04:29:50, before the first
hourly target. The forecast files contain no future observations.

* All 11 release inputs and the common water matched. The western forcing
  first became constant at the forecast issue. Re-encoding the isolated
  control with each published daily file's own scale and offset reproduced
  all 3,600 stored values at 30 distinct channels exactly. Two series
  use channel 489. Use `control` against `trial` to isolate the inlet
  effect, and `deployed` against `dsm2` to compare stored EC fields.
  The two PSU series use the same conversion from channel conductivity
  for each candidate.
* Collinsville, Mallard Island, Port Chicago, Martinez, Grizzly Bay and
  Hunter Cut lie in the Bay handoff. Their Delta EC values are separate
  comparisons of the underlying network, even where the map displays
  the Bay layer. Their normal forecast records do not include a Delta
  conductivity snapshot. The manifest preserves the last measured value,
  count and input checksum at each of the six sites. No missing historical
  snapshots were fabricated.
* Run `python prospective.py` to verify the archive. Pass the observation
  SQLite path for station RMSE in CSV form. Score only lead hours 6–119,
  requiring readings after the freeze and within half an hour of the
  target. A missing score stays blank. The first eligible target is Dec 27
  at 10:00 UTC. The last is Jan 1 at 03:00 UTC. Allow observation feeds time
  to catch up. Partial scores cannot establish a pass.
* Preserve the 5% harm limit at every gauge and lead window. Require the
  three primary targets to improve against both models. Check repeat starts
  from different tides and river conditions before any operational change.
