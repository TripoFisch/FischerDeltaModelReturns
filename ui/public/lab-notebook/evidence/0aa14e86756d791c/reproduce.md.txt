# Reproducing the prism and current tests

## Recheck the result tables

From this study directory run `python quickcheck.py` with Python 3.11+ and NumPy. This check needs neither network nor a model installation. It verifies the checksum of [issue-sums.npz](issue-sums.npz) and the 17 reports in [its index](issue-sums.json). Each key begins with the report stem. The arrays retain the launch times as UTC seconds, the model names, station order for levels, and per-launch support and residual sums for five forecast bands. For levels the dimensions are issue, site and method. Current records instead have one site and bin per file. For currents, signed residuals are along-axis and absolute errors are vector lengths. `wrong` counts sign errors on common active readings.

The [checker](quickcheck.py) reconstructs 1,350 primary level errors and 1,100 primary current errors together with their signed and absolute statistics. It verifies the 26 compressed unit-response kernels, pressure-work and conservation limits as recorded in their score tables, profile closure and laboratory range arithmetic. For 20 current-bin year and horizon combinations no paired score was supported. The [run log](checks.txt) also records six tests of the physical and time calculations, style checks and nine input locks. The public aggregates are intended for independent score arithmetic. They do not reproduce model predictions for other issue times.

## Snapshots and dependencies

Use a scratch checkout with LF line endings. The studies use the Sturgeon 2.1.3 research snapshot from the [strait study](../bay_strait_20261229/reproduce.md). Keep all historical inputs intact. From this directory the following verifies the precomputation and pre-scoring locks, including relative references to files from the older study.

```sh
for f in *.sha256
do
  sha256sum --check --quiet "$f" || exit 1
done
```

The original reports use [archived NOAA CO-OPS tide and current records](../bay_strait_20261229/receipts.json) and [shelf study records](../bay_shelf_20261229/support.json). Source credits, versions and plans are recorded in those studies. The [survey receipt](survey.json) references the [original checksum](../scorecard_20261225/second/inputs.json). The public [Chesapeake input log](chesapeake-source.json) contains all three request URLs, hashes, origin and retrieval times. The [district request](district-source.json) failed, so the profile calculation relies on no archive image or copied chart data.

A private optional archive named `prism-traces.tar.gz` has SHA-256 `7f970b48137aeaa199b873c55c7f8598ff888438a1a1fe69abea192a7f5213a4`. Extract that archive in a separate scratch directory and verify it against [this checksum list](traces.txt). It has the two survey samplings, meshes, calculated fields, hourly meter arrays, profile harmonics and the three CBF terrain tiles. No raw agency inputs or large model workspace are required for the public check.

For a full replay first recreate the two older studies' numerical scratch outputs. In particular, the [strait replay](../bay_strait_20261229/reproduce.md) provides the three compressed input files in its study directory plus `outage-{develop,transfer}-{1,5}.npz` and `{meter}-{develop,transfer}-{1,5}.npz` in the strait scratch area, including the supported second-bin files. See [its supplementary archive guide](../bay_strait_20261229/supplement.md) for obtaining the original `survey.pmtiles` in the same scratch area. Restore the Bay–Delta region's mapped water and shoreline files in the disposable checkout. The [shelf replay](../bay_shelf_20261229/reproduce.md) provides `inputs.npz` and `forecast-{1,5}.npz` in its own scratch area. Do not download new protected evaluation periods or substitute different survey files. Revised measurements represent a separate replication.

## Full offline replay

Use the environment from the earlier studies including UTide 0.3.1, SciPy, PyProj, Shapely, PMTiles, Rasterio and Matplotlib. Run only on a scratch copy. Scripts write into the working directory. Set `ROOT` to the checkout and `RESEARCH` to its separate scratch parent.

```sh
export V="$ROOT/tools/validation"
export STRAIT="$V/bay_strait_20261229" SHELF="$V/bay_shelf_20261229"
export SS="$V/bay_prism_20261229" ST="$RESEARCH/build/prism"
export PYTHONPATH="$SS:$SHELF:$STRAIT:$V:$ROOT/python:${PYTHONPATH:-}"
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1
mkdir -p "$ST"
cd "$SS"
python -m pytest -q -p no:cacheprovider *.py
```

A cached replay can start from `bed.npz` and `extended.npz` in the optional archive. To regenerate the terrain from the original survey, run `python prism_mesh.py build` first. The original safety assertion in `connected` stops at the four northern wet edge pixels **after** issuing `survey.json` and `bed.npz`. Confirm that exact failure and compare the receipt. An unrelated failure must stop the replay. Use `python prism_domain.py build` for the revised geometry in that case. Omit the build option on a cached replay.

```sh
python prism_domain.py
python prism_harbor.py
python prism_modes.py
python prism_plot.py
python prism_levels.py
python prism_meter.py
python district.py
python district_plot.py
python prism_sums.py
python prism_months.py
```

The [profile station list](district-sections.md) preceded the district runs. The [Chesapeake design](chesapeake.md) preceded its geometry and tide calculation. Use the three historical TIFFs named `chesapeake-0.tif` through `chesapeake-2.tif` in `ST`, verified by [the receipt](chesapeake-source.json). A fresh collection in a clean separate copy invokes `python chesapeake_source.py` with no existing receipt or TIFF files. It stops on an unavailable reply or a cumulative 100 MB limit. Verify the new byte hashes before comparing runs. The site's modification of an export container can change its hash even when the grid values are identical. Recheck the grid if necessary.

```sh
python chesapeake_case.py geometry
python chesapeake_case.py tide
python chesapeake_plot.py
python quickcheck.py
```

The computational figures are generated from the saved survey and solution arrays. The ocean-side gate, the canal assumption, the absence of density coupling and the distinction between steady sources and harmonic forcing all matter to the laboratory interpretation. This material is for research and education.
