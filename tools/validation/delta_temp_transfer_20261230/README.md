# What carries over to the next temperature forecast?

Seven historical starts from August to November 2026 were used for development. No protected windows are opened here. Observation time and the time a measurement first reached the forecast system can differ. This archive was retrieved later. Results describe retrospective replays and sensitivity tests.

## Questions and evidence

| Test | Comparison | Results |
| --- | --- | --- |
| [Spatial weather](delta-transfer-space.md) | Does the earlier gauge adjustment work with a spatial weather field? | [Matched station scores](combined.json) |
| [Gauge age](delta-transfer-delay.md) | Delay only the local observation while excluding both paired thermometers from the restart. | [Support and errors](delay.json) |
| [Need for adjustment](delta-transfer-need.md) | Compare the adjustment with the pre-issue model discrepancy. See the [clock clarification](clock-note.md). | [Heat and error checks](need.json) |
| [Instrument screen](delta-transfer-instrument.md) | Separate isolated steps from persistent water changes. | [Continuity and stress tests](instrument.json) |
| [Uncertainty](delta-transfer-intervals.md) | Use only earlier elapsed windows for symmetric temperature ranges. | [Coverage and width](interval.json) |
| [Atmospheric transition](delta-transfer-join.md) | Remove the air or wind transition before integrating heat. | [Transport scores](join.json) |
| [Aligned clock](delta-transfer-clock.md) | Use a forecast valid at issue to estimate a weather offset. | [Transport scores](aligned.json) |

The original heat calculation is called fallback. L uses single-cycle forecast air and wind with a pre-issue humidity and cloud cycle. Travel adds a thermometer-based water initialization. I, D and N refer to inverse-square, inverse-distance and nearest weather station contrasts. P omits the target and a paired thermometer from the water initialization under inverse-square weather. Local estimates at thermometers can still use their own past. The daily temperature ranges have no direct fish observations.

For the water comparison, compute root mean square error at each thermometer, average stations within a start and then average starts equally. Restrict holding comparisons to the precise support shared with prior thermometers. Scores in the separate instrument and interval studies use the units and weighting in their protocols. In the interval tables, coverage is a fraction and width is the full distance in degrees Celsius. The interval score adds ten times the distance outside the range to its width. Smaller scores are better. A high coverage rate alone can reward an excessively wide range.

## Reproduction

Follow the [temperature archive](../delta_temp_cycles_20261230/README.md), [spatial weather](../delta_spatial_air_20261230/README.md) and [marine air protocol](../delta_marine_air_20261230/plan.md). W and X point to the earlier trusted local cases and working archives. REF is the unchanged observation database. X needs the spatialair arrays, marineair single-cycle files, water labels, travel and weather series and earlier single-cycle inputs. Never load untrusted water caches. Keep personal paths, temporary solver files and original data outside the repository. Use a new private OUT folder. Run from the project root with assertions enabled.

```sh
V=$PWD/tools/validation
Q=$V/delta_temp_transfer_20261230
export PYTHONPATH="$PWD/python:$V/delta_temp_cycles_20261230:$V/delta_light_20261230:$V/delta_water_tags_20261230:$V/delta_travel_heat_20261230:$V/delta_sky_heat_20261230:$V/delta_thermal_memory_20261230:$V/delta_quality_paths_20261230:$V/delta_heat_mud_20261230:${PYTHONPATH:-}"
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 RAYON_NUM_THREADS=1 MKL_NUM_THREADS=1
python "$Q/checks.py"
mkdir -p "$OUT/warm" "$OUT/join" "$OUT/aligned"
for m in combined delay interval
do
  python "$Q/$m.py" "$X" "$REF" > "$OUT/$m.json"
  cmp "$Q/$m.json" "$OUT/$m.json"
done
python "$Q/instrument.py" "$REF" > "$OUT/instrument.json"
cmp "$Q/instrument.json" "$OUT/instrument.json"
for k in 08-19 09-03 09-18 10-03 10-18 11-02 11-19
do
  python "$Q/need.py" "$k" "$W" "$X" "$OUT/warm"
  python "$Q/join.py" "$k" "$W" "$X" "$OUT/join"
  python "$Q/aligned.py" "$k" "$W" "$X" "$OUT/aligned"
done
python "$Q/need.py" verify "$X" "$REF" "$OUT/warm" > "$OUT/need.json"
cmp "$Q/need.json" "$OUT/need.json"
for m in join aligned
do
  python "$Q/$m.py" verify "$OUT/$m" "$REF" > "$OUT/$m.json"
  cmp "$Q/$m.json" "$OUT/$m.json"
done
```

The nine short checks use synthetic examples and the published reports. They include a scale that deliberately differs from the temperature error, rejected future training windows, an unchanged observation record, a real step versus an isolated spike and both one-hour and three-hour transitions. Full reproduction also checks earlier station clocks, budgets and control scores.
