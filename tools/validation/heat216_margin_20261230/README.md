# Comparing point temperature forecasts

This research bundle changes no production forecast. Each study plan in this folder has a matching dated entry in the lab notebook. Start with [the seven launch dates and common measurements](design.md). The [earlier-year transfer plan](transfer.md) sets its own eligibility and scoring rules.

## What the tests found

The new rules adjust predicted water temperature at instrument locations. They leave simulated channel water and heat fluxes unchanged. The seven 2026 development starts cover 39 station and start combinations. Root mean square error is calculated at each station first, then averaged within each launch and finally across launches. Later starts with missing stations do not silently lose weight.

| 2026 comparison | Mean error in °C |
|---|---:|
| Hold the last measured temperature | 0.84688 |
| Archived weather run L | 0.87128 |
| Earlier initialized channel calculation | 0.81555 |
| Earlier local point forecast | 0.54180 |
| Share gradual changes equally | 0.51111 |
| Weight gradual changes by shared water origins | 0.50966 |

Real origin labels were unconvincing in a permutation comparison. Equal sharing held up better to missing stations. Truncating thermometer history by an hour left overall gains, but the first-hour error doubled. The available forecast extends to 334 hours on six starts and 332 hours on one. Of the 50,345 temperature pairs, 156 fall in the first hour, 3,587 in the first day, 22,081 in days two through seven and 24,677 in days eight through fourteen. Day fourteen contributes 3,256 pairs and stops short of the full day. The hourly and daily counts overlap.

The 2024 check uses 142 earlier historical launches, a seasonal forecast with different inputs and daily mean errors. Do not compare the two years numerically as a version history. The 2024 interior daily error changed from 1.00723°C to 1.00712°C with equal sharing. Rivers worsened from 1.07411°C to 1.08657°C. Neither local response scaling nor learning from completed forecasts passed both regions. Keep sharing experimental. Historical retrieval clocks cannot establish timely receipt. No paired competitor forecast was present.

## Audit without private observations

From the repository root using Python 3.11 or newer with assertions enabled, run

```sh
V="$PWD/tools/validation"
H="$V/heat216_margin_20261230"
python -IB "$H/audit.py"
```

The standard-library audit checks summary arithmetic, common support, control agreement with prior studies, permutation counts, outage fallback, delay comparisons and earlier-year controls. It does not reconstruct withheld private measurements. For the first nine questions, each study JSON contains ordered score fields, per-site observation counts, forecast digests, controls and station omissions. Additional evidence includes [ebb direction](ebb-direction.json), [source permutations](relabelled.json), [donor omissions](outages.json) and [delayed launches](delay.json). Positive gains in judge.py mean lower error. The 2024 summaries include scores by day, launch month, site, omission and fortnightly spacing.

## Fresh 2024 calculation

Use an empty scratch folder OUT outside the repository and the research Python environment with the earlier [seasonal inputs and dependencies](../bay_hybrid_20261228/reproduce.md). Set V and H as above. Run in a fresh shell from the repository root after activating that environment.

```sh
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 RAYON_NUM_THREADS=1
export PYTHONPATH="$V/bay_hybrid_20261228:$V/bay_seasonal_heat_20261228:$V/bay_thermal_year_20261227:$H:$PWD/python:$PYTHONPATH"
for s in season transfer response earned; do
    python "$H/$s.py" "$OUT"
done
```

These scripts reconstruct the fixed historical controls with pre-2023 coefficients and hourly temperatures through issue. They check eligible hourly coverage on each forecast day, daily means and reference errors to within 1e-8°C. Compare scores and the replay receipts in OUT with the corresponding JSON files. The period was previously open for seasonal research. No reserved campaigns or new years are requested.

## Private development reconstruction

Use a fresh shell with the frozen 2026 research environment, V and H as above and an empty scratch folder OUT. W is the read-only archive of the earlier six hydrology starts. Export X as the read-only archive with the September 18 extension and the prior weather, origin tracers, channel temperatures and local estimates. REF is the frozen observation database checked by the earlier temperature study. The database and intermediate arrays remain private. Inputs are frozen at the digests recorded in the earlier studies. No download or live token is needed.

```sh
export X
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 RAYON_NUM_THREADS=1
export PYTHONPATH="$H:$PWD/python:$V/delta_light_20261230:$V/delta_water_tags_20261230:$V/delta_travel_heat_20261230:$V/delta_sky_heat_20261230:$V/delta_thermal_memory_20261230:$V/delta_quality_paths_20261230:$V/delta_heat_mud_20261230:$PYTHONPATH"
python "$H/checks.py"
python "$H/inputs.py" "$W" "$X" "$REF" "$OUT/matched"
for s in margin cycles ebb coherent dissent kinship attribution dropout; do
    python "$H/score.py" "$s" "$OUT" "$REF"
done
for s in ebb attribution dropout; do
    python "$H/$s.py" "$OUT" "$REF"
done
python "$H/lateness.py" "$X" "$OUT" "$REF"
```

The [bounded research implementation](shadow.py) requires a common issue, integer seconds, simultaneous hourly or quarter-hour forecast grids, a finite series per participating site and at least three other eligible sites. Every trajectory must have been computable at issue. Pass the latest receipt across **all** its dependencies. Unknown or late receipts exclude the column by default. Missing and excluded columns are returned unchanged with a false flag. The historical comparisons deliberately request retrospective handling of receipts. Never use post-issue measured temperatures as forecast trajectories.
