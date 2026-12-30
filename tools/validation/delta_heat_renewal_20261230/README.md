# Initial temperature, forecast weather and local observation contrasts

Three historical tests use the same open starts of August 19, September 3 and 18, October 3 and 18 and November 2 and 19 in 2026. These dates informed earlier work. The [earlier seasonal inventory](../delta_early_water_20261230/README.md) and available water caches cannot provide another complete independent start. Protected periods remain sealed. None of these methods changes an operational setting.

## Checks without private inputs

Run `python tools/validation/delta_heat_renewal_20261230/audit.py` with standard Python 3.11 or later and assertions enabled. It reads the evidence in this folder, reproduces weighted scores and vetoes, compares the old experimental controls and checks the counts and clocks. The original station errors require private data for reproduction.

## Interpreting the measurements

The observed water temperature is a point sample. The simulation predicts a volume-weighted channel temperature. Six thermometers can reveal discrepancies, including biases from instrument position, model geometry and heat inputs. Their calibration and collection errors are unknown. Only accepted, unflagged CDEC water temperatures in degrees Celsius on exact quarter hours enter the comparison. A site needs at least 48 forecast measurements for a start. The [pairing code](../delta_sky_heat_20261230/pairing.py) ends at 334 hours except for November 19, which ends at 332 hours when the water history ends. No result covers a full 336 hours.

Compute squared differences on each common time series, average them and take the square root. Average station errors within each start and then give the starts equal weight. The bias decomposition separately averages squared errors and squared biases across the 39 station and date combinations equally. This ratio is descriptive. It cannot allocate blame between model, location and instrument. Withholding a pair removes those initial water updates, while any inputs already present in the original solver remain in all arms.

## Test 1. Cross the weather and the early restart

[Registration](plan.md) and [results](results.json). The original fallback weather run is base. C changes temperatures in channels and storage after the first 25 hours of a seven-day warmup, using the [earlier thermal influence calculation](../delta_heat_influence_20261230/README.md). W reruns C with three disjoint pairs withheld, reporting each location from the run missing its pair. L substitutes the [single archived weather forecast](../delta_sky_heat_20261230/README.md). CL and WL carry C and W into L. The private weather run codes base and C within the restart receipts map to L and CL on the scorecard. C0 through C2 correspond to WL. The separate code C supplied to the weather helper specifies the previously recorded L weather treatment.

All 35 new runs retain the same flows. Compare the entire control to the L thermal digest, every restart to earlier updates and the six thermometer histories through issue to the prior calculation. Check relative conservation below 1e-7. For each weather packet verify its fingerprint, forecast cycle, issue and the latest NOAA release records from the [weather clock study](../delta_marine_air_20261230/README.md). NOAA release evidence for source products does not establish when every downstream service responded. Every early thermometer value used is measured no later than its restart. All were retrieved after issue. Without evidence of timely receipt, these updates are retrospective. No claim about an archived production forecast is warranted.

## Tests 2 and 3. Separate forecasts at measured points

The [contrast test](contrast.md) compares survival of a local temperature offset, constant offset, repeated tidal and daily offset and simple continuity. The [weighting test](shares.md) separates surviving temperature, surviving water and newly arrived water. Both use the [frozen pulse tests](../delta_water_tags_20261230/README.md). Compute these postprocessing diagnostics only at monitored locations. No temperature tendency is fed into the solver. In [contrast results](contrast.json) and [weighting results](shares.json), base is CL. The common reference discount comes from the [prior disagreement test](../delta_temp_cycles_20261230/delta-temperature-agreement.md), available in the full-period comparison. Its initialization differs. The paired reference hold is the last measured temperature within 25 hours, without an issue-time retrieval guarantee. The three arms in the weighting test use exactly the same recent station history. Neither hour labels nor model clocks are fitted to observed outcomes.

## Private reproduction

Use revision 398654263 with this folder, the rebuilt native module from that revision and original Python dependencies. Start with the [thermal influence setup](../delta_heat_influence_20261230/README.md), preserving the earlier Python path. Restore the verified private arrays in X/heatinfluence and X/tags, and follow the weather study for X/sky, X/sky_extra and X/season/09-18. W is the original six-start water archive, X is the shared private experiment root and REF is the frozen read-only observation archive. Use a fresh empty private subdirectory of X for OUT. Keep the archive and arrays outside version control.

```sh
set -eu
V="$PWD/tools/validation"
H="$V/delta_heat_renewal_20261230"
export PYTHONPATH="$NATIVE:$V/delta_heat_influence_20261230:$PYTHONPATH"
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 RAYON_NUM_THREADS=1
mkdir "$OUT"
python "$H/tests.py" -v
python "$H/cross.py" "$W" "$X" "$REF" "$OUT"
python "$H/grade.py" "$OUT" "$REF"
python "$H/contrast.py" "$OUT" "$REF"
python "$H/shares.py" "$OUT" "$REF"
for name in results contrast shares
do
    cmp "$H/$name.json" "$OUT/$name.json"
done
```

The optional `--available` on grade.py writes only prelim.json for an incomplete run. It cannot satisfy the joint decision. The final evidence uses all paired exclusions.
