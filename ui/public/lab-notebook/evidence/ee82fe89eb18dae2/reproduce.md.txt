# Reproducing the Bay–Delta experiments

Use an isolated copy of Sturgeon v2.1.3 at `d4fb95abab589f11f09d7b3989f2552fe0bf83df` with the local research files named in [receipts.json](receipts.json). The reference is the earlier guarded salt analysis in [the previous study](../bay_slough_physics_20261228/README.md), or guarded solar temperature prediction where stated. Dated notebook records give each question and its decision. A later experiment cannot make a previously examined date blind again.

The reports, source, station scores, inputs for temperature reconstruction, key forecast traces and hashes remain local. The additional generated replay arrays named under `cache` in the receipt are in the separate research archive `replays873.tar`. Its entries are plain array files relative to this directory. Check the digest and expected filenames before restoring into a disposable copy. Running the experiments writes new files beside their source. The cache is optional when rebuilding completely. Original hydraulic packages are private. No operational data need to be changed. Never load an untrusted serialized state.

## Workspace and clocks

Follow [the earlier replay instructions](../bay_slough_physics_20261228/reproduce.md) for the native extension, unmodified salinity packages, quarter-hour observations, input checksums, prior studies and the six private warm starts. Keep each case in its own scratch directory under `RESEARCH/hypothesis`. The [comparison archive](../salinity_matched_reference/README.md) is checked against 53 source hashes by the preceding QUAL reader. The original absolute package locations are in that reader. Preserve archive identities if moving them.

Start from a project workspace with the repository at `src`, a writable scratch directory `build`, the original terrain and raw archives in `input`, and a clean environment with the pinned libraries available. Use separate Python processes. Several older studies have the same short module names.

```sh
export ROOT="$PWD/src"
export POOL=/srv/fdmr-compute/salinity
export RESEARCH="$PWD" VAL="$PWD/src/tools/validation" OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 RAYON_NUM_THREADS=1
export FORK="$VAL/bay_fork_pressure_20261228" SHAPE="$VAL/bay_channel_shapes_20261228" TIDAL="$VAL/bay_tidal_flux_20261228"
export FR="$VAL/bay_franks_20261228" WD="$VAL/bay_west_delta_20261228" TR="$VAL/bay_tidal_reach_20261228"
export OLD="$VAL/bay_slough_physics_20261228" SS="$VAL/bay_hybrid_20261228"
export PYTHONPATH="$SS:$OLD:$TR:$WD:$FR:$VAL/bay_exchange_20261228:$FORK:$SHAPE:$TIDAL:$PYTHONPATH:$VAL"
export PYTHONPATH="$PYTHONPATH:$ROOT/python:$RESEARCH/native"
cases="aug19 sep03 oct03 oct18 nov02 nov19"
```

The first five starts are at 08 UTC, followed for 336 hours. The November 19 start is at 12 UTC for 332 hours. Time stamps are ends of 15-minute output periods. Twenty-four paired readings are needed in each error window. A missing anchor precludes the hold comparison. Neither a missing observation nor a disqualified estimate becomes a measurement of zero. Exclude eight conductivity sites from initialization. Keep mixed geography and its five-site sensitivity separate. These are development replays with historical inputs, including reconstructed forcing. Do not use the project reserve.

## Local transport, geometry and pressure

Use the earlier terrain and water files, the two zipped inputs listed in the receipt and the same map extracts. [West Delta observations](west_field.md) and [island openings](reach_field.md) distinguish measured positions from inferred splits. The preparation scripts `west_geometry.py`, `liberty_ports.py`, `station_survey.py` and `sonde.py` retain those checks. To generate the transport extension and run its tests use the root workspace.

```sh
python -B -c 'from reach_policy import prepare; prepare("src/python","build/hybrid")'
PYTHONPATH="$RESEARCH/build/hybrid:$PYTHONPATH" python -B -m pytest -q -p no:cacheprovider "$SS/test_policy.py" "$SS/test_sample_risk.py"
```

Each copied Rust source tree is independent. Generate the trees once in the empty workspace below. Always use separate Cargo targets for the builds and the corresponding tests. Reusing one target directory during an early check selected a different test executable. The independent builds matched the extension digests and passed their suites. See [the build results](solver-builds.json).

```sh
for tag in clock_source valve_source path_build pressure_build
do
    python -B "$SS/$tag.py"
done
for tag in clock valve inertia pressure
do
    export CARGO_TARGET_DIR="$RESEARCH/build/separate-$tag"
    cargo build --offline --locked --release -p fdmr-py --manifest-path "build/$tag/Cargo.toml"
    cp "$CARGO_TARGET_DIR/release/libfdmr_py.so" "build/$tag/fdmr_py.so"
done
```

For the minimum valve, momentum and pressure suites run `cargo test --offline --locked --release -p fdmr-math` with each copied manifest and its own build directory. Use `DELTA_RESEARCH_VALVE=minimum`, `RESEARCH_LENGTH_RATIOS` set to 4,096 comma-separated ones for the inertia test or `RESEARCH_PRESSURE` set to 4,096 zero characters for the pressure test. Keep these values local to the tests. Trial scripts set their own values. The default model is untouched.

Use these families in a fresh process per case. Set `c` to the short date, `pkg` to the corresponding package and change directory to `$RESEARCH/hypothesis/$c`. Append the exact variant names in the corresponding effects file where the command takes a list. Symbols in [the hydraulic report](water.md) are the actual run names.

- Prepend `$RESEARCH/build/hybrid` to the search path only for the marked transport trials. Run `local_trials.py "$c" one baseline route mean nodes edge flat ordered antioch fill drain` and `fronts.py "$c" single frontspread limited slack terminal limitall`. The first controls and the route capture must reproduce the reference. Use `route_budget.py` for route accounting, `port_daily.py` and `shared_delta.py` for common-site comparisons.
- Use `station_survey.py "$c"`, then `vertical_current.py` and `density_columns.py` with the case and the names from [vertical](vertical-effects.json) and [density](density-effects.json). Use `vertical_fit.py` to test station amplitudes. A vertical profile is a hypothesis when the actual sampling depth is uncertain.
- Rebuild the paired layouts using `breach.py`, `layout_review.py` and `clock_trial.py` with package then date then variant. Compare null and closed controls before interpreting any open port. The clock build is used for logged, tight, half and quarter step trials. Compare each against its own closed layout.
- Prepend `$RESEARCH/build/valve` for `valve_trial.py "$pkg" "$c"`, then `liberty_test.py`, `stored_tide.py`, `loop_trial.py`, `steady_head.py` and `impedance.py`. Use package and case first. Use the route tests before the stored-tide reconstruction. Check both the water and salt identities in `solver_checks.py`, `island_review.py`, `store_check.py`, `signed_transport.py` and `impedance_check.py`.
- Prepend the inertia build for `path_trial.py` and `mesh_trial.py`, then the pressure build for `pressure_trial.py`. Run one variant per process as shown here. `path_review.py` compares common hydraulic and salt clocks across dates.

```sh
for m in lengthref lengthmass lengthdrag lengthboth lengthabove lengthbelow;do PYTHONPATH="$RESEARCH/build/inertia:$PYTHONPATH" python -Bu "$SS/path_trial.py" "$pkg" "$c" "$m" || exit 1; done
for m in meshfull meshup meshdown meshmass meshdrag meshboth;do PYTHONPATH="$RESEARCH/build/inertia:$PYTHONPATH" python -Bu "$SS/mesh_trial.py" "$pkg" "$c" "$m" || exit 1; done
for m in headzero headboth headup headdown meanboth headfine meanfine;do PYTHONPATH="$RESEARCH/build/pressure:$PYTHONPATH" python -Bu "$SS/pressure_trial.py" "$pkg" "$c" "$m" || exit 1; done
```

Use `common_screen.py GROUP 0 ARMS...` in this directory to recreate paired and regional tables for a group. Group names beginning with water trigger the extra hydraulic checks. Use the keys in `GROUP-effects.json` in order. The earlier local screens also include target-specific tests via `paired_review.py`. Hydraulic studies use signed flow and reversal scores as well as tracer errors, with details in each plan.

## Starting salinity and sensor response

Return to the original Python and native search path. Commands in each case directory use previously frozen water, not one of the altered hydraulic solutions. With the ordinary reference available run the following in each of the six case directories.

```sh
for tag in issue_water parcel_stress network_trial tidal_gain localization sample_risk
do
    python -B "$SS/$tag.py" "$c"
done
```

In the study directory run `parcel_stress.py scores`, `choose_location.py` and `choose_risk.py` to reproduce the two selections. Use `common_screen.py` as above for origins, spaces and footprint. `change_skill.py` partitions squared excess error. `forecast_components.py`, `gauge_prediction.py`, `renewal.py` and `report_stress.py` in that order make the point estimates. First generate both stress scopes. `channel_reproduce.py` and `parcel_check.py` verify the two portable routines.

```sh
cd "$SS"
python -B instrument_stress.py
python -B instrument_stress.py --risk
for c in $cases
do
    cd "$RESEARCH/hypothesis/$c"
    python -B "$SS/instrument_stress.py" "$c" 0 34 omit west east high low
    python -B "$SS/instrument_stress.py" --risk "$c" 0 34 omit
    python -B "$SS/second_pass.py" test "$c"
done
cd "$SS"
python -B stress_check.py omit
python -B stress_check.py west east
python -B stress_check.py high low
python -B stress_check.py --risk omit
python -B second_pass.py screen
```

These checks reuse arrays only for the same dated case and starting state. Within the dated private scratch area `sensitivity` holds regenerable full trajectories. The index retains their hashes and the study retains their matched scores. The omit test removes a new increment only. West and east mean minus or plus one cell along the channel axis, irrespective of compass direction. High and low adjust the earlier instrument values for both physical analyses, leaving comparison records alone. For the separate point-only stress the baseline solver stays unchanged.

The only passing first probe was expectation. Run the case step below per date. During screening use the three test channels first. Full results are separate from the probe aggregates. Run coupled_report only if every physical stress passes.

```sh
for c in $cases
do
    cd "$RESEARCH/hypothesis/$c"
    python -B "$SS/second_pass.py" expectation "$c" omit west east high low
done
cd "$SS"
python -B second_pass.py expectation score omit west east high low
# Only after complete qualification
# python -B coupled_report.py expectation
python -B salt_report.py
python -B water_report.py
python -B holding_report.py
python -B daily_report.py prior traceoldoutside pusholdoutside
```

Compare metrics before comparing byte hashes across software versions. The computational environment and package checksums are recorded in the receipts.

## Temperature and uncertainty

Use a fresh shell and the common environment above. Put the earlier water temperature studies first for thermal imports only. Keep the original weather archives and study locks. Loading previously examined years reproduces their scores, without creating new validation data.

```sh
export TEMPST="$VAL/bay_seasonal_heat_20261228" YEARST="$VAL/bay_thermal_year_20261227"
export PYTHONPATH="$TEMPST:$YEARST:$PYTHONPATH"
cd "$SS"
python -B thermal_memory.py
python -B thermal_scores.py
python -B thermal_anchor.py
python -B thermal_recovery.py
python -B thermal_peer.py
for y in 2024 2026 2025 2023
do
    python -B thermal_years.py "$y"
done
python -B thermal_supplement.py
python -B wave_review.py
python -B -c 'from climate_freeze import verify; verify()'
python -B climate_memory.py confirm
python -B climate_verify.py
python -B memory_verify.py
python -B thermal_report.py
python -B temperature_ranges.py
python -B range_context.py
python -B range_report.py
python -B range_reproduce.py
python -B shared_warming.py
```

The two locked choices matter. For the sequential correction the [2025 selection](transfer-lock.json) was sealed before that evaluation. For the seasonal correction, train with `climate_score.py` followed by `climate_memory.py` only in a separate scratch checkout using the 2019–2022 archives. Evaluate 2024 and 2026 for development. The [2023 selection](climate-lock.json) binds the primary method to its source and training inputs. Preserve the pinned coefficient files and run the verification command above before replay. The seasonal method never trains or scores on 2025. The original collection code is in `earlier_data.py`, `historical_heat.py` and `climate_loader.py`. Reissued public measurements may differ from those frozen here.

Hourly temperature data are evaluated by measurement time. They do not include verified delivery histories. For the earlier thermal experiments, at least 18 common hourly samples support a daily error. For uncertainty reporting, form the full 24-hour prediction without knowing which future gauge hours will be missing and compare it with the measured mean of those eligible days. That distinction prevents the target mask from choosing an interval in advance.


## Verifying experiment identity

Run `score_check.py` with the secondary array cache restored to compare every saved station score and each matching QUAL comparison with the time series. The audit covers station identities, sample masks, time steps, full and partial leads, measurement errors and the competitors. The two families first produced a series named spread. The calibration family keeps that key. The older ordered subcell test now uses frontspread in [fronts.py](fronts.py). A new six-date simulation with the identical physical policy recovered all earlier scores. [The recovery receipt](subcell-audit.json) and [its verification code](restore_front.py) document the one-time recovery. Further reruns use the distinct name directly.

The optional thermal and conductivity helpers use explicit receipt information by default. Their replay modes are only for the historical datasets described here. The [study decisions](README.md) do not change the deployed solver or the protected reserve.

## Additional salinity checks

Use the same six private water cases, Python path for transport and unmodified observations as above. Rebuild the reference simulations, including the paired input perturbations, before using them. Use an isolated copy and keep each case in its own directory. For each of `survivor`, `moving_water`, `phase_fit`, `dilution` and `consensus`, first run the nominal simulation in each case and the matching selection in the study directory.

```sh
for c in $cases
do
    cd "$RESEARCH/hypothesis/$c"
    for method in survivor moving_water phase_fit dilution consensus
    do
        python -B "$SS/$method.py" nominal "$c"
    done
done
cd "$SS"
python -B select_survivor.py
python -B choose_moving.py
python -B phase_fit.py check
python -B choose_phase.py
python -B dilution.py check
python -B choose_dilution.py
python -B choose_consensus.py
```

Each probe has a simulation in every case followed by a score in the study directory. For example, with the nominal survivors and the original dated inputs, use the following shell function and calls.

```sh
run_checks() {
    method=$1
    shift
    for c in $cases
    do
        cd "$RESEARCH/hypothesis/$c"
        python -B "$SS/$method.py" probe "$c" "$@"
    done
    cd "$SS"
    python -B "$method.py" screen "$@"
}
run_checks survivor fullmargin fullgain
run_checks moving_water carryflux carryturn carryboth
run_checks phase_fit --first phased phasecommon phasegain swingfit swingcommon swingrepeat
run_checks phase_fit --rest phasegain
run_checks dilution --first fraction fracgain logwater loggain resolve fracpower tidalpower
run_checks consensus --first central50 central68 central80
for name in moving phase dilution consensus
do
    python -B "choose_$name.py" final
done
python -B competitor_swings.py
python -B western_report.py
python -B shared_input.py
python -B gauge_gaps.py
python -B daily_report.py prior traceoldoutside pusholdoutside
python -B score_check.py
```

None qualified for further activation. The selection in `survivor-choice.json` ranks only the nominal tests. Check the paired probes before drawing any conclusion. For example, [the missing Sherman input](probe434-fullmargin-robust-omit-summary.json) stopped that method. The upper bound on the original physical and instrument perturbations is recorded in each study plan. Private rerun caches are disposable after the per-station verification. The score verification uses the ordinary arrays from the research cache described above, without recalculating a trajectory for every probe.

## Weather and temperature

Run the preceding temperature reconstruction first to restore `build/transfer-YEAR.npz`. Use the same thermal import paths. The hourly series and predictions are in °C. A water day ends at 08 UTC. A forecast at that clock may use only earlier observations or observations exactly at the cutoff. No particular measurement delivery time is implied.

The derived data are sufficient for scoring without network access. Each [earlier weather source](air-history.json) and [scheduled weather forecast](air-vintages.json) links its byte ranges, checksums, archive timestamps and extracted values where available. The six daily tables named `air-daily-YEAR.json` and `air-extra-YEAR.json` supply each 14-day weather trajectory. The five `native-air-YEAR.json` files give the coarse grid corners. Treat these as frozen inputs. The archive is [NOAA GEFS](https://registry.opendata.aws/noaa-gefs/), member c00. These data come from an earlier initialization, with three fixed valid times per day. We only inspected the additional calendar after [freezing the five-day response](weather-choice.json).

Use the following commands in a disposable copy. Ensure Python and numeric dependencies match the receipts when checking exact hashes. Preserve existing model choices. For the two early fits the selection checks are byte-sensitive. Test `weather_transfer.lock()` before altering any of its inputs. Regenerating the primary results creates fresh files that should agree with the frozen versions under the original environment.

```sh
cd "$SS"
python -B -c 'import weather_transfer as w; assert w.lock()==w.learned.read("air-choice.json")'
python -B weather_transfer.py score
python -B air_queue.py
python -B queue_review.py
python -B air_everyday.py pilot
python -B air_everyday.py
python -B weather_report.py
python -B weather_reproduce.py
python -B weather_stress.py
python -B weather_bands.py
python -B weather_risk_report.py
python -B extended_heat.py
python -B spatial_air.py
python -B weekly_exposure.py
python -B weekly_decisions.py
python -B week_report.py
python -B thermal_peaks.py
python -B lead_report.py
```

To reproduce the first two fits separately, run `air_response.py` and then `air_exchange.py`. The historical choices were created once with `weather_transfer.py lock` after scoring the initial calendar, then `daily_weather.py freeze` after evaluating the interleaved calendar and alternatives. Both are create-only operations. Keep the original files as the comparison standard. The 2025 water data previously used for the separate sequential correction remain outside these weather experiments.

A fresh recovery of the raw archive is optional and needs network access and ecCodes (2.50.2 in the original retrieval). Use `noaa_air.py collect`, `air_history.py collect`, `alternate_cycles.py collect`, `daily_weather.py collect` and `air_fortnight.py collect`. The corresponding decoding actions are `audit`, `audit`, `verify`, `verify` and `verify`. Keep an independent copy for comparison. Actual retrieval timestamps differ on a fresh download. Compare content digests and archived vintages before considering a rerun identical. The raw archive can change. `native_air.py` expects receipts from the same retrieval as its raw files. It reuses all identity and timing checks while recovering the four uncombined grid values.

The [weather helper](../notebook_source_snapshots/7b54fa07731ad2cc/weather_memory.py.txt) has no network dependencies. It uses a compatible seasonal model and a complete single vintage, with explicit clocks for initialization and arrival. See its [tests](../notebook_source_snapshots/74afdca24f0d325d/test_river_weather_memory.py.txt) for examples. The physical salt solver and weather service do not import research scripts. For a current evaluation all calibration, start and delivery conditions would have to be met in practice.

The [spring selection](spring-choice.json) used `spring_clock.py freeze` before the earlier 22 starts. It must remain byte-identical. Keep [the derived fields](spring-inputs.json) when working offline. Optional online recovery uses `spring_clock.py collect` and `spring_clock.py verify` in sequence after arranging the same source archive and decoder as above. Compare the issue time and content digests. For the additional tests run the following from the same directory.

```sh
python -B -c 'import spring_clock as s; assert s.lock() == s.read("spring-choice.json")'
python -B spring_test.py
python -B extended_safety.py
python -B spring_after.py
python -B extended_report.py
```

The last two steps report all alternatives after the spring trial. See [the combined table](long-weather.md) for a clear separation of trial and follow-up.

## Earlier spring transfer

The [spring transfer](may.md) uses dates never previously scored here as spring predictions in 2023 and 2024. Water levels and salt are outside this test. Preserve the original, create-only `may_data.py freeze` output. The old water and weather data, site fits and archived selections must all be present before running. Keep the derived December water files and previous climate and weather files. Earlier December 1 to January 1 CDEC requests supply only the missing lookback. The original archives supply the days before December 1.

From the workspace root, with the same weather environment as above, run the following offline. The trial will first verify the [frozen inputs](may-choice.json). It checks that the three-day prediction matches the portable method. The report independently recomputes the scores from each of the two saved forecast error arrays. Its daily means use all forecast hours for thermal excursion counts and matched hours for forecast error.

```sh
python -B "$SS"/may_trial.py
python -B "$SS"/may_report.py
```

Optional raw recovery uses `may_data.py collect-water` and `may_data.py collect-air` from the workspace root, then `may_data.py verify` to validate the original selection, decode all fields and rebuild derived files. This requires the public CDEC and NOAA archives. Preserve the existing evidence separately to compare with any revisions. [2022](december-2022.json) and [2023](december-2023.json) list the extra water sources, flags and checksums. The [2023](may-air-2023.json) and [2024](may-air-2024.json) weather records contain the archive issue and valid times, object metadata, extracted temperatures and byte hashes.

The first run stopped at a mask verification before scoring. NumPy moved an advanced station index to the first axis when used together with a scalar column index. [The original freeze](may-choice.json) and [corrected freeze](may-checked.json) differ only in the filenames for the lock and the split index on the observed daily column. The 2023 arrays were captured before the assertion and compared for exact equality after the correction. To reproduce the original hashes from the corrected scripts, substitute `may-choice.json` for `may-checked.json` in both May scripts and substitute `daily[:, ix, :, 0]` for `daily[:, ix][..., 0]` in the trial. Keep the corrected files to run the checks.

For the [extra delay tests](buffer.md) use the same restored summer inputs. Run `python -B "$SS"/buffer_trial.py` followed by `python -B "$SS"/buffer_report.py`. The first step compares the stored temperatures against every earlier paired seasonal, short and smoothed aggregate to within 1e-9°C. The second verifies the root mean square error at three lead windows and all daily temperature range counts. These steps require no network or retraining.


## Research code preserved with the notebook

The eight optional Python files used here are archived as plain text. To run these experiments, restore the files in a separate checkout of the tested version. Run the following from the repository root before using the commands above. The paths and checksums in the original frozen method selections refer to this layout.

```python
import hashlib
import json
from pathlib import Path

record = json.loads(Path("tools/validation/bay_hybrid_20261228/receipts.json").read_bytes())
for target, saved in record["snapshots"].items():
    payload = Path(saved).read_bytes()
    assert hashlib.sha256(payload).hexdigest() == record["library"][target]
    with Path(target).open("xb") as handle:
        handle.write(payload)
```
