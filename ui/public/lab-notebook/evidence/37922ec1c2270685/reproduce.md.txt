# Reproduction guide for the California shelf tests

## Check the scores without downloading observations

The public study includes compressed forecast errors only. From this directory with Python 3.11 or later and NumPy installed, run

```sh
python verify_shelf.py
python verify_ofs.py
```

[The first checker](verify_shelf.py) recomputes paired RMSE, absolute error and signed bias on the 2021 weather comparisons, including two different station masks. It checks the file hashes in [errors.json](errors.json) first. Files named `errors-{bay,coast}-{primary,delay5,finite}.npz` store UTC seconds in `issue` followed by named forecast-minus-observation arrays with dimensions launch × hour × station. The station order is in [support.json](support.json). The second [checker](verify_ofs.py) recomputes the centered seven-station comparison from [the paired errors](errors-sfbofs.npz). Both use hourly errors in metres and preserve unavailable values. Do not infer the absolute difference between two vertical datums from a centered residual.

## Source identities

* [Station and weather receipts](sources.json) contain 86 CO-OPS responses and 840 GEFS index and pressure identities. [Station support](support.json) gives measured levels, scatter indicators, flags, readiness and forecast-cell locations in summary form. The raw government data remain external.
* [The NCEI catalog record](ncei.json) includes reply sizes, UTC clocks, SHA-256 hashes, geographic support and paths of the archived NOAA forecasts. A January 5 AWS listing did not return the station product. The NCEI catalog included it. An initial NCEI text query timed out. The successful subset used binary DAP2. All 14 station forecasts were recovered without downloading any full ocean model file. The conservative response allowance counted 3,952,175 bytes including unsuccessful requests, within the 20 MB budget.
* [Footprint metadata](footprint.json) identifies Natural Earth and NASA assets, the plotted stations and the projected water-path checks. The NASA image is visual context only. Its pixels were not georeferenced to select the offshore route. The station-to-model shoreline check uses the repository's existing [mapped water](../../../regions/sf-bay-delta/display_water.json) derived from OpenStreetMap contributors and Protomaps.
* [The return experiment](shelf-return-plan.md) uses the [previous atmospheric records](../bay_strait_20261229/supplement.json) and [station records](../bay_strait_20261229/receipts.json). The old weather fields and `outage` arrays are read-only.

## Full calculation

Use a disposable checkout with an external scratch directory. The scripts produce reports in the current directory. Keep immutable outputs from this run separately. The checked versions are in [the execution log](checks.txt). The dependencies include the preceding [strait study environment](../bay_strait_20261229/reproduce.md) and Sturgeon's adapters. Only the helper functions in that study are reused. No live forecast service is needed.

For the commands below set the environment so that `$ROOT` is the repository root and `$RESEARCH` is writable scratch outside it. The earlier strait raw files for a full 2023–24 replay go under `$RESEARCH/build/strait` as described there. In particular it needs the pressure directory, original barometer files and both `outage-{develop,transfer}-{1,5}.npz` arrays. Neither of the two independent NumPy checks above needs those dependencies.

```sh
export SS="$ROOT/tools/validation/bay_shelf_20261229"
export STRAIT="$ROOT/tools/validation/bay_strait_20261229"
export ST="$RESEARCH/build/shelf"
mkdir -p "$ST"
export PYTHONPATH="$SS:$STRAIT:$ROOT/python:$PYTHONPATH"
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1
cd "$SS"
```

Fetch only when the private source cache is unavailable. Each tool reads cached responses first. The pressure subset is sequential and limited to 105 MB, including index and local receipt storage in the running check. The archived payload itself was 85,073,089 bytes. A changed HTTP timestamp, source hash or coverage can lead to different support. Preserve a changed reply as a new reconstruction. Do not overwrite the originals.

```sh
python archive_shelf.py fetch stations
python archive_shelf.py fetch gefs
python shelf_support.py
python footprint.py fetch
python ofs_subset.py fetch
python ofs_probe.py fetch
python ofs_station.py fetch
```

For an offline replay omit network collection and run `python shelf_support.py`, `python footprint.py` and `python ofs_station.py` on the cached inputs. The metadata probe is optional. It recreates requests used to identify the DAP service and station columns. The first binary metadata response succeeded with a 20-second timeout. The collecting variant allows 60 seconds for binary subsets. Newly generated receipt timestamps may differ even if all original source bytes match.

The [original lock](locked.sha256) preceded forecast scoring. The first run halted when the instrument report asked for the held-level control, absent from its smaller panel. We corrected one conditional in the report builder to request only supplied controls. The [regression test](shelf_checks.py) reconstructs the original line and verifies its hash. It also checks [the previous outputs](pre-repair.sha256) against the new replay. They were byte-identical. No prediction, threshold, exclusion or score formula was changed. [The corrected lock](current.sha256) preceded the rerun. The [clock checks](clock.sha256) and [cross-year test](return.sha256) came later with their own registrations. One import in the clock checker was corrected before it could read any data.

```sh
python shelf_forecast.py
python shelf_scores.py
python shelf_fronts.py
python offshore.py
python high_water.py
python metrology.py
python verify_shelf.py assemble
python ofs_match.py
python verify_ofs.py
python cycle_clocks.py
python other_years.py
python -m pytest -q shelf_forecast.py shelf_scores.py shelf_fronts.py footprint.py metrology.py high_water.py ofs_match.py shelf_checks.py
```

From the preserved evidence in a checkout with LF line endings, check the hashes before regenerating any report or receipt.

```sh
sha256sum --check --quiet current.sha256
sha256sum --check --quiet pre-repair.sha256
sha256sum --check --quiet clock.sha256
sha256sum --check --quiet return.sha256
```

[Timing log](clock.txt) · [Cross-year log](return.txt) · [Numerical checks](checks.txt)

The optional local research archives remain outside Git. The shelf input, pressure path and prediction trace archive has SHA-256 `7afc5f900f1b1bef74d3a7693f7f085259160d7beca4803dbe501e74b557fcad`. The 2023–24 pressure subset and return forecasts have SHA-256 `4dabb706f39ee6f7c412d7a1bbfcd2f50a2b0e4b416c2ad19741d000527566ba`. These files are conveniences for local audit. They do not substitute for the raw archive when checking retrieval clocks.
