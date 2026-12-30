# Delta suspended sediment studies, 30 December 2026

This is an offline study on the research copy of Sturgeon at ec061996c0a66ca42f8b67437160c7a8f47845d5. No candidate is connected to the active solver, scoring service or public forecast.

## What was measured

The verification series contain continuous sensor estimates, not direct dry-mass samples collected throughout the forecast. All quoted concentration errors use mg/L. Root mean square error (RMSE) gives large misses more weight. Mean absolute error (MAE) describes the average size of a miss. We first calculate each error for each start and station, then average starts within a station and weight the five stations equally. Holding means repeating the newest earlier measurement on the same future ticks. There is no independent DSM2 sediment forecast here. A competitor comparison is unavailable.

* **Inland** uses frozen public CDEC series at Rio Vista, Mallard Island, Holland Cut, Old River at Highway 4 and Turner Cut. [The earlier optical study](../delta_mud_clock_20261230/README.md) defines the matched quarters. The configured north and south power laws convert the correct site-specific NTU or FNU measurement to an estimate of suspended solids. The original fit does not establish equal response between instrument types. Electrical conductivity is unrelated to this conversion. No optical record is removed because the residual is large. The very high Rio Vista reading remains in every main score. Omitting each period's largest measured concentration is a sensitivity check only. No optical verification station supplies the model.
* **Older laboratory observations** come from [the paired field study](../delta_ssc_field_20261230/README.md). Use one shallow, matched day and the actual gauge's optical unit. The delayed sensitivity uses 181 paired days across stations, analyzed at least 90 days before the first origin. The same days qualify at each start. The resulting spread includes transport, depth and sampling differences. It is neither a certified sensor precision nor a confidence interval for a given hour.
* **Source** forecasts use USGS 11455780 at Benicia, 71 ft and 19 ft above the bed. The continuous estimates at both heights are measured in mg/L. A simple mean is a proxy for a cross section. Testing this supply on later pairs is separate from testing the five downstream and upstream stations. Only the incoming part of the modeled flow contributes to the quoted source scores. This direction comes from the estimated net stage-boundary flux at Martinez. It is not an observed current at Benicia.
* The three archived starts are 18 October and 2 November at 08 UTC and 19 November at 12 UTC in 2026. Score 336, 336 and 332 hours respectively. The seven-day prehistory at the first start has incomplete USGS support. The earlier tide analogue is reproduced only on November 2, where its historical gate and modeled start coincide. The 19 November water replay starts 172 hours before issue. No pre-issue observation has a confirmed on-time receipt pair at Benicia. Most tests therefore use measurements by observation timestamp, including the issue. The shadow audit makes this optimistic assumption explicit. Water runs may include later revisions.
* There are 17,745 matched inland quarter-hours over 14 station-periods. October Old River has no future support. Its 617 November 2 readings lack an eligible prior reading. Keep those in the full comparison and use 17,128 readings in 13 station-periods for comparisons with holding. Weekly scores use available ticks, including the shorter final period. Daily results show forecast lead in 24-hour blocks. Full and paired values therefore answer different questions.

## Running the checks

Use the project Python environment with NumPy, pytest, the regular Python packages and the local native extension from the study checkout. Keep BLAS and OpenMP at one thread. The neighboring validation modules are imported by the driver. For the small shadow tests alone, use NumPy and pytest.

```sh
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
D=tools/validation/ssc216_memory_20261230
B=tools/validation/ssc216_benicia_20261230
python -B -m pytest -p no:cacheprovider -q "$B/check_shadow.py"
python -B "$D/reproduce.py" test
```

Replaying the model also requires the trusted archived study inputs. Only code, protocols, previous public summaries and scored statistics are in the research tree. Never unpickle a downloaded file. From the repository root, set these variables.

* `W` is the trusted earlier solver output directory. The October and first November subdirectories are named `10-18` and `11-02`. Each and the root November 19 directory has `network.pickle` and `wired/operated-quality.json`. The [source and water manifest](../delta_mud_clock_20261230/report.json) checks these two hashes before use. The control's all-channel concentration output must reproduce the stored digest.
* `OBS` is the earlier mud-clock directory with the six matched station JSON files under `web`, using the same manifest. `ARCHIVE` is the trusted pre-issue bundle's station database. `REF` is the final verification snapshot for November 19. [Original archive instructions](../delta_ssc_checks_20261230/replay.md) cover both files. Their expected SHA-256 values are recorded in the Benicia source results. They are opened in immutable read-only mode.
* `MODEL` and `OUT` are distinct, new private directories. The first contains temporary arrays and the second receives the nine aggregate result files.

```sh
python -B "$D/reproduce.py" replay --water "$W" --archive "$ARCHIVE" --model "$MODEL"
python -B "$D/reproduce.py" grade --water "$W" --archive "$ARCHIVE" --model "$MODEL" \
  --backfill "$REF" --observations "$OBS" --out "$OUT"
```

Each replay uses the same incoming sediment forcing held after the issue except for the explicit sea tests. Grade regenerates the nine evidence files in a new directory and compares hashes before reporting success. Exact numerical reproduction can depend on the arithmetic environment. On the study guest the replays ran independently per start, with the same sequential scripts per start.

## Reading the evidence

* [Stress memory](protocol.md) and [numerical refinement](refinement.md) use the unchanged prior transport loop and a finite sediment bed. The trace's shear is always the original hydraulic shear. The altered stress is used for erosion only. The 32-step slack test originally failed its tolerance and the convergence test retains that fact.
* [Encounter-driven settling](../ssc216_collisions_20261230/protocol.md) compares sediment speeds at the same water state. Surveyed floc speeds and earlier fixed classes are discussed in [the earlier two-size test](../delta_mud_age_20261230/delta-mud-flocs.md).
* [Station estimates](../ssc216_signal_20261230/protocol.md) use no observations from the forecast interval to update the model. The fitted slope is a diagnostic at a sensor only. The archived array of 100 pre-issue modeled quarters is used for alignment.
* [Source forecasts](../ssc216_benicia_20261230/protocol.md), [missing records](../ssc216_benicia_20261230/gaps.md) and [portable shadow](../ssc216_benicia_20261230/shadow.md) are evaluated separately from [mass routing](../ssc216_benicia_20261230/transfer.md) and [depth weighting](../ssc216_benicia_20261230/weights.md). The standalone tide_wake module requires explicit receipt times. In the shadow comparisons each supplied receipt is deliberately set to collection time. This is a simulation of instant delivery. The actual receipt rejection is in the original source results.
* The propagation tests check nominal loads on 300-second steps, distinct from absolute load errors calculated only on observed 900-second quarters. The first load check exposed rounded single-precision sums. The script uses double-precision summation without changing the stored hydraulic samples. Each replay independently checks the transport ledger. A quarter index in the propagation output starts at 1 for 15 minutes after issue.
