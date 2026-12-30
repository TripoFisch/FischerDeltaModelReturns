# Delta sediment checks on November 2 and 19

These tests require the matching prebuilt development archives on the research host. The notebook publishes summaries, code and hashes. Raw station databases, hydraulic caches and working matches stay private. The earlier case is diagnostic because hydraulic inputs can include information that arrived later. Only the prescribed SSC source uses a strict input timestamp cutoff in the earlier case. The November 19 case also uses late-retrieved measurements. Neither case demonstrates an issued forecast.

## Required inputs

- `PKG` is the offline November 19 issue bundle. Its gauges.sqlite provides issue-limited model inputs and earlier observation support. The separate `REF` file is the published November 19 observation backfill used only for verification of the November 19 run.
- `NOV` is private scratch containing the preceding experiment's operated-quality.json and ssc.npz. Generate these using the original input reconstruction and solved start described in delta-heat-mud-20261230. Run that experiment's water.py with `PKG` and `WORK/network.pickle` first.
- `WORK` is private scratch with that locally generated hydraulic cache and channels.json, the JSON list of grid.channel_ids in array order. A matching order is also produced by the shared earlier hydraulic preparation in delta_quality_paths_20261230/catalog.py. See scores.json for its SHA-256. Use only trusted, locally generated caches. Never open downloaded pickle files.
- `MAP` is the pinned Sturgeon Delta geometry used in water_support_20261230. Check its SHA-256 against gauges.json before comparing. The configured distance in feet and the map projection are independent measures of position.
- `OUT` is a new private output directory. Do not put pairs.csv in the notebook.
- The repository's Python package and native extension must be installed. Run from the repository root. The checkpoint is bac46efdce3f08a0c78f3aa712ed290d44c2248f plus the attached study scripts.

## Commands

```sh
D=tools/validation/delta_ssc_checks_20261230
PRE=tools/validation/delta_quality_paths_20261230
python "$D/check.py" "$REF" "$NOV/ssc.npz" "$WORK/channels.json" "$OUT"
python "$D/stations.py" "$MAP" > "$OUT/gauges.json"
for mode in simultaneous quadrature combined ten
do
    python "$D/finite.py" "$mode" "$WORK" "$NOV" "$OUT"
done
for mode in boundary load repeat phase anomaly
do
    python "$D/ocean.py" "$mode" "$WORK" "$NOV" "$REF" "$OUT"
done
for day in 10-18 11-02
do
    mkdir -p "$WORK/$day"
    python "$PRE/catalog.py" "$PKG" "$WORK/$day/network.pickle" "$day" > "$WORK/$day/water.log"
    python "$PRE/prepare.py" "$PKG/gauges.sqlite" "$WORK" "$day"
    python "$D/prior.py" "$WORK/$day" "$PKG/gauges.sqlite" "$OUT"
done
python "$D/pulse.py" "$WORK/11-02" "$PKG/gauges.sqlite" "$OUT"
python -m pytest -q python/tests/test_sediment_coverage.py
```

The exact replay uses the real archive with individual identifiers and timestamps. The tests exercise the arithmetic and safety checks on synthetic inputs without station files. No unknown observation is filled in a verification pair. A missing held observation excludes the station from that paired comparison.

## Files and interpretation

- scores.json contains separate matched counts, station and 24-hour error scores, issue support and native sensor units. The model is the cross-sectional channel mean. The paired held value is the latest measured time no later than issue. The corresponding observations can have later retrieval dates. There is no independent direct laboratory SSC series.
- gauges.json records the map distance and nearest channel tests. bed.json combines the output of finite.py, keyed by mode. ocean.json combines the output of ocean.py, keyed by mode. Each key is a complete original output object. transfer.json contains the two prior.py summaries keyed by month and day. pulse.json contains the full-data and single-observation sensitivity checks. All errors, concentrations and biases are in mg/L unless explicitly labeled. Times are UTC epoch seconds.
- The comparison script applies the existing regional turbidity conversions documented in regions/sf-bay-delta/dsm2.toml. The earlier Delta calibration is described there. The mapping distance is to a centerline. The sediment sensor records need not coincide with the channel mean. All held and modeled scores use exactly the same observed moments.
- The root-mean-square and mean absolute error aggregates are arithmetic means of the separate station errors. A heavily sampled station therefore cannot dominate simply by reporting more often. Nearby readings are autocorrelated, so no claim of significance follows from the sample count.
- Boundary predictions after issue are evaluated using separate upper and lower continuous USGS estimates at Benicia and their simple mean. They are a forecast of the model's own input, separate from the five inland proxy checks. A positive modeled current is directed into the network. The transport changes no mass in the other runs. Only the planned boundary alternatives change mud supplied by incoming ocean water.
