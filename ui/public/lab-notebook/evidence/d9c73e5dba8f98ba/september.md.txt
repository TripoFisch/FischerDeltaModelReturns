# Additional September test

The public cadence study (`bay_cadence_20261227`) ran the free trajectory before these trials. Use the 4 December 2026 package, keep the protected archive out of scope, reuse the research build in [the study guide](reproduce.md) and [the initial condition guide](restart-atlas.md). This is a historical replay. The time series from the supporting agencies are subject to revision. Do not use a recapture with a different checksum as though it were the same test. Keep inputs, local caches and model runs in private scratch. Only load caches produced by your own run.

Start on 18 September 2026 at 08 UTC with a 7-day warmup. Stop on 2 October 2026 at 08 UTC. The evaluation interval has no overlap with the original six. Its initialization overlaps the end of the 3 September comparison. The gauges are known, and the previous study already showed unadjusted results at eight. This exercise evaluates selected hypotheses on another start. It cannot establish new-year performance, live telemetry latency, or a matched DSM2 result.

## Procedure

Separate network retrieval from private runs. Give the public fetch access to the study scripts, the earlier Montezuma study for the gauge reader and an empty work directory. The four public files have separate hashes. Freeze before and after separately even where the exact launch record repeats.

```bash
python -B september_sensors.py
```

Rebuild the earlier six-date fields first. Include the compiled extension when running the forecast. Run September water and the calibrated source path on the same pinned code used for those fields. All paths in the commands below are relative to the study directory. `run_group` is in restart-atlas.md.

```bash
python -B september_control.py
python -B september.py
python -B september_predict.py
for c in $CASES sep18; do python -B stability.py "$c"; done
run_group stability ablate onlymud onlycyg onlysnc widecyg widesnc
python -B september_predict.py cloudzero inverse leastref leastup leastlow leastswap leastanti leastfast leastslow leastmap onlymud onlycyg onlysnc widecyg widesnc anchormed fluxunbound fluxshort capshort floatfast floathalf pastfast pasthalf
python -B september_scores.py
python -B marginal.py
```

The first control deliberately tests the current solver against the old state. The failed comparisons are retained. The second records the difference between endpoint and integrated discharge from the same step, checks every legacy water field and all 10,752 published values, then uses only the current solve. Hashes of the initial state, samples, input files and sensor clocks provide separate controls. The rehearsal checks all 47 positions on a previous date. The September forecast step reads the launch and weight cache only. The next step verifies all prediction checksums, order, timing, positivity and budgets before reading the target arrays. The authority and station-card extractions represent the same two instruments. Their hourly and quarter-hour versions, unfiltered and screened rows and timing challenges must never be counted as independent gauges.

Each standard site uses its most recent reading within six hours for persistence. For each additional marsh instrument require the reading exactly at launch. Use at least 24 points in a band and only supported stations. At most 43 standard sites and 2 western sites can contribute. Agency comparisons use quarter-hour filtered values unless stated otherwise. Conductivity is in µS/cm. Historical changes to instrument scale and sampling depth are unknown. The ±3% and 15-minute tests bound sensitivities.

The marginal comparison reuses each station, lead and date on identical support. A change smaller than 1e-7 µS/cm counts as unchanged in its directional summary. All six previously fitted dates are separate from this additional start. The two-station correction and the broader point inversion are separate calculations. A difference from the release cannot identify which part helped.

