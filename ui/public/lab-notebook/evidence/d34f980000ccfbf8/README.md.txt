# Delta light, temperature change and daily ranges

These five development studies use seven previously examined starts. The last day only includes observations through hour 334, or 332 on November 19. No record below is evidence of an issued operational forecast. Historical weather archives can reflect later processing. Hydrology comes from reconstructions. The protected verification periods are separate.

- [Cloud moments](delta-cloud-square.md) and [forecast sunlight](delta-forecast-light.md) rerun the same heat budget. L uses archived air temperature and wind with a prior weekly humidity and cloud cycle. The baseline uses the fallback surface forcing. Check [cloud results](cloud.json) and [sunlight results](direct.json) for matched errors, single-date deletions and individual stations. Hold uses the latest prior thermometer where eligible.
- [Daily ranges](delta-fish-days.md) and [change prediction](delta-fish-change.md) use identical elapsed days and hourly support for each comparison. [Daily results](bands.json) and [change results](change.json) pool site-days. The two bands describe observed temperature ranges in the region configuration. They establish neither habitat quality nor whether a fish was there.
- [Native observations](delta-change-native.md) test the forecast changes at the original quarter hours. [Results](native.json) include both pooled and station-balanced errors. Calculate each site's root mean square error first, average sites within a start, then average starts equally. Changing an estimate at a thermometer leaves all water, heat and tracer states untouched.

## Reproduction

Use the project Python environment, compiled transport helpers and trusted inputs from the [water tags and weather switch](../delta_water_tags_20261230/README.md) and [travel and weather](../delta_travel_sky_20261230/README.md) studies. Set W and X as there. Use the original six cases and the extra September 18 case, the two weather directories, the switch, tags and travelsky arrays, and the pinned [radiation input](../delta_sky_radiation_20261230/driver.json) under X/radiation/driver.json. REF is the frozen reference database. The archive and raw arrays stay private. Set OUT to an empty scratch directory. Run from the repository root.

```sh
V=$PWD/tools/validation
Q=$V/delta_light_20261230
export PYTHONPATH="$PWD/python:$V/delta_water_tags_20261230:$V/delta_travel_heat_20261230:$V/delta_sky_heat_20261230:$V/delta_thermal_memory_20261230:$V/delta_quality_paths_20261230:$V/delta_heat_mud_20261230:${PYTHONPATH:-}"
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 RAYON_NUM_THREADS=1 MKL_NUM_THREADS=1
python "$Q/checks.py"
mkdir -p "$OUT/cloud" "$OUT/direct"
for d in 08-19 09-03 09-18 10-03 10-18 11-02 11-19
do
  python "$Q/sky.py" "$d" "$W" "$X" "$OUT/cloud"
  python "$Q/sunlight.py" "$d" "$W" "$X" "$OUT/direct"
done
for k in cloud direct
do
  python "$Q/judge.py" "$k" "$OUT/$k" "$REF" > "$OUT/$k.json"
  cmp "$Q/$k.json" "$OUT/$k.json"
done
for k in bands change native_clock
do
  python "$Q/$k.py" "$X" "$REF" > "$OUT/$k.json"
  j=$k
  if test "$k" = native_clock
  then
    j=native
  fi
  cmp "$Q/$j.json" "$OUT/$k.json"
done
```

The five checks work without the private case archive. They cover a synthetic dark interval with energy, invalid intervals, incomplete days, a future thermometer deliberately supplied to the anchor, and alignment of control scores. The full replay requires matching forcing and channel digests. The change script reads the published bands table to guard the comparison. No fitted adjustments, release settings or station-specific corrections result from these runs.
