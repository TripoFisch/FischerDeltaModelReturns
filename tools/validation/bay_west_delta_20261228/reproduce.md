# Reproducing the eight experiments

Use Sturgeon 2.1.3 (d4fb95abab589f11f09d7b3989f2552fe0bf83df) with the preceding local science records and the versions in [receipts.json](receipts.json). This date set is a development set. Historical forcing can use conditions reconstructed after issue. No current feeds, issued forecasts or protected cases are needed. Earlier work describes the [offline environment](../bay_fork_pressure_20261228/README.md) and [case preparation](../bay_franks_20261228/reproduce.md).

## Recheck stored predictions

Set ROOT to the repository, VAL to its tools/validation directory and WD to this directory. Use a matching compiled fdmr_py on PYTHONPATH and the dependencies in the receipts. Run in a clean process. These checks read the retained station series and the earlier six observed arrays. Scratch caches and external gauge services are unnecessary.

```sh
export VAL="$ROOT/tools/validation"
export WD="$VAL/bay_west_delta_20261228"
export FR="$VAL/bay_franks_20261228"
export FORK="$VAL/bay_fork_pressure_20261228"
export SHAPE="$VAL/bay_channel_shapes_20261228"
export TIDAL="$VAL/bay_tidal_flux_20261228"
export PYTHONPATH="$FR:$VAL/bay_exchange_20261228:$FORK:$SHAPE:$TIDAL:$ROOT/python:$PYTHONPATH:$VAL"
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 RAYON_NUM_THREADS=1
cd "$WD"
python compare_west.py --check
python joint_scores.py --check
python assessment.py --check
python reports.py --check
python -B -m pytest -p no:cacheprovider -q test_west.py
```

The checked numeric tables use the specified libraries for exact regeneration. Use the retained series with a tolerance if comparing different math libraries. The graph uses Python Imaging Library default fonts. Its PNG checksum can vary by library version.

## Recreate the numerical runs

Use a disposable checkout for regeneration. Source hydrodynamic files, archived external inputs, the raw gauge database and elevation rasters remain outside the notebook. The input identifiers and hashes pin the archive. Export RESEARCH pointing to a private scratch directory with input/extract.zip and input/dem.zip. Set POOL to the directory with the original read-only salinity packages. In this work those were frozen-20261204 and nov19-frozen. The job used six isolated case directories in parallel. The loop below also runs sequentially.

```sh
cd "$WD"
python branches.py
python transect.py
mkdir "$RESEARCH/replay"
for c in aug19 sep03 oct03 oct18 nov02 nov19
do
  pkg="$POOL/frozen-20261204"
  if test "$c" = nov19
  then
    pkg="$POOL/nov19-frozen"
  fi
  mkdir "$RESEARCH/replay/$c"
  cd "$RESEARCH/replay/$c"
  python "$WD/water.py" "$pkg" "$c"
  python "$WD/paths.py" "$c"
  python "$WD/arm.py" "$c"
  python "$WD/trial.py" "$pkg" "$c" graph flat both broad paired bounded edge
  python "$WD/verify_west.py" "$c"
  python "$WD/background.py" "$c"
done
cd "$WD"
python diagnosis.py
```


Do not load caches supplied by others. Each one is local to that replay and disposable after verification. Run the stored prediction checks again. Dispersion, solver hydrology, boundaries and historical observation arrays are fixed for the paired comparisons. Each path ledger retains separate channel-to-node volume, incoming conductivity times volume, reverse volume, reverse load, and the last two columns for the incoming share routed to the target. Ports are ordered by the keys in the same file. Multiplying conductivity by volume gives a tracer inventory, not kilograms of sodium chloride.

Use [west_start.py](west_start.py) for the new local comparison. The independent runner [verify_west.py](verify_west.py) demonstrates how to pass the configuration, unchanged water and only the preceding 25 hours of measured and modeled history. The three input names and parallel channel identities belong to this regional adapter. The geometric and data checks fail on unsupported topology. The [pool test](envelope.py) requires all three meters. A skipped installed channel correction stays skipped. The separate pool test never relaxes the channel rules. No test patch, future observation or station error table enters the initialization function.

## Reading the files

- Graph and flat test two possible inventories before any warmup. The principal archive starts at zero August 4. November 19 uses the separate archive beginning July 23. Observations are restricted to the preceding 25 hours at initialization. The full pre-issue history is then simulated again.
- Both and broad test the two-route and wide-route-only corrections. Arm is the projected gauge. The two neighboring cell centers quantify position sensitivity. Paired combines the projection and both routes. Bounded adds the corroborated pool correction. Edge omits the sign test. Existing and revised compare the prior and bounded starts on additional matched river corrections.
- The lead windows are open at the left and closed at the right, sampled every 15 minutes. Each matched record gives the number of readings, support, root mean squared error, mean absolute error and signed bias. The eight spatially excluded gauges occupy columns 2 through 9 counting from zero. No random partitions were made.
- M2 is a joint least-squares estimate on the same available timestamps with a constant, trend and periods of 12.4206, 12, 23.9345 and 25.8193 hours. Timing is model minus gauge wrapped to the nearest half-period. Closely spaced constituents and weak observed amplitudes limit interpretation over two weeks. Conductivity is a salt proxy. This is a test of the salt signal carried by tides, separate from a water-level tide benchmark.
- Software tests use the repository test extras. In the original checkout, run the following from ROOT with the native module and project Python on the path. No downloads occur during the tests.

```sh
python -B -m pytest -p no:cacheprovider -q -rs python/tests/test_{delta*,dsm2*,emmaton*,transport*,network_salt*,river*,salt*,salinity*,shadow*,land_restart,forecast*,biology*,fish*,tracer*,biofilters*,calibration,channel*,coast*,columbia*,ecostress,hydrographic*,marsh*,sediment,thermal*,tidal*,water*}.py
```

All 696 software tests passed, as did the nine study tests. Earlier test runs without the optional spreadsheet and fish-data readers skipped seven. No live biology prediction was evaluated here.

