# Gate currents over the full February campaign

Actual hourly historical SFBOFS brackets outperform zero current across all 32
February 2017 Gate transects. A model-only, depth-uniform control improves the
aggregate comparison further. Fixed timing and position probes do not explain
that difference; separate within-profile checks identify a vertical-shape
problem under the stated observation-support assumptions. No production model
or current correction changes here. See [RESULTS.md](RESULTS.md) for gains and harms.

The frozen [plan](plan.json) has SHA256
`384626dd460bf39b6c4cb4916b5e97beaedf90e7a1cddfabd5c2ba429a304a90`.
It predates all additional model-current retrieval and scoring. The earlier
[59-file audit and ten-minute snapshot](../gate_adcp_benchmark/README.md) were
already exposed development evidence. This is a broader retrospective
diagnostic, not a new independent holdout or validated forecast gain.

## Observation and model support

All 32 February files, 9,843 exported ensembles and 1,653,624 bins are retained in
the intake counts. Source clocks use the authors' fixed PST, UTC−08:00; exact
offset-aware timestamps are retained. The original `clock_utc` string supplied
by the preceding parser contains `-08:00`, and denotes the correct instant;
numeric epoch seconds drive the temporal operator. No local-machine timezone
conversion is used. Original clock tokens, elapsed time and averaging count
remain in `profiles.json.gz`. Every exported February ensemble averages five
acquisitions, but integration endpoints are not exported. Comparison time is
the nominal ensemble start, without invented averaging bounds.

The [primary paper](https://doi.org/10.1007/s12237-021-00929-y), source README,
clock reconciliation and all original USGS receipts are retained in the preceding
audit. The README defines bin depth as including ADCP depth and blanking value.
The geographic realization is undocumented; this diagnostic conditionally
assumes compatible conventional geographic coordinates. March/June clock and
duplicate defects remain in the preceding audit; those campaigns are outside
this frozen temporal cohort. Provider-bad contemporary CDIP currents stay excluded.

Twenty original native fields cover 17 UTC on February 27 through 12 UTC on
February 28, from the [NCEI monthly SFBOFS archive](https://www.ncei.noaa.gov/thredds/catalog/model-sfbofs-files/2017/02/catalog.html).
Each field's actual time, epoch, units, east/north vector attributes, native mesh
and wet flags are checked. All field objects, response headers, source hashes
and acquisition attempts are retained. One previously retained field is reused
only after its hash matches.

For each point and actual time bracket, the operator finds the native containing
triangle, uses its face vector and barycentrically interpolates node-dependent
interfaces `-(h + zeta) * siglev`. It integrates the native 20 layers over the
observed 0.5 m cell, independently at each bracket, then interpolates the two
vectors in time. Both brackets must have finite, wet, full-depth support. No
nearest-water relocation or surface/bed extrapolation occurs. Historical native
longitudes are wrapped from 0–360 degrees in float64 arithmetic.

The depth-uniform control preserves the local **full modeled-column** depth
mean. It does not preserve the mean over the observed subset; its total-error
change can involve both observed-profile bulk and vertical shape. Separate
within-profile MSE decomposition and deep-minus-shallow contrasts isolate the
shape evidence. Fixed ±30 minute shifts and 25 m east/west/north/south position
probes use identical within-panel support. No gain, lag, amplitude or bias is
fitted. Position probes are not an asserted GPS error distribution.

## Public reproduction

Install NumPy and SciPy; pytest is needed for tests and Matplotlib only for the
optional figure. From the repository root:

```sh
python -m pytest --import-mode=importlib tools/validation/gate_current_followup -q
python tools/validation/gate_current_followup/reproduce.py
```

The second command verifies the manifest and 32 paired-block hashes, extracts
eight compact archives into a fresh temporary directory, independently checks
scalar metrics and native-space/time witnesses, and regenerates every result
field. It is offline and leaves published evidence unchanged. Original-file
extraction is checked separately by `check_originals.py`; public reproduction
does not claim to repeat that extraction without the original ZIP/native files.

For a standalone download, extract `reproduction-support.tar.gz`, then save all
eight `paired-cells-*.tar.gz` files inside the extracted
`gate_current_followup/evidence/` directory. Check `delivery-manifest.json` and
run `python reproduce.py` inside `gate_current_followup`. The support bundle
contains the complete code, compact receipts and the preceding snapshot pairs.

`check.py RESEARCH_ROOT` and `check_originals.py RESEARCH_ROOT` are read-only by
default. `--report NEW_PATH` explicitly writes a new receipt and refuses an
existing path. The first actual receipts are preserved unchanged, together with
their exact executed checker sources as `.py.txt` files. The later read-only
wrapper changes do not change the arithmetic.

Each `paired-cells-*.tar.gz` holds four NumPy NPZ blocks. Arrays are `profile`,
`depth`, `interval`, `obs`, `percent_good`, `predictions`, `status` and
`derivative5s`. Prediction branch and status-code order are declared in
`inventory.json`. All 683,208 eligible finite observed cells are present;
unsupported predictions are NaN with explicit status codes. The eight archives
contain no executable objects; readers use `allow_pickle=False`.

`results.json` contains every method, depth, quality, chronological-third and
individual-transect panel. `all-panel-metrics.csv` flattens all 3,453 method/panel
rows, including differences versus zero, native and uniform in all three RMSE
weightings. Positive differences are harms. `operator-witnesses.json.gz`
contains complete geometry, native vertical vectors and actual brackets for
128 deterministic profiles. The independent reviewer also reconstructs every
profile decomposition and deep/shallow contrast from the public paired arrays.

## Full retained-source execution

The private compute root is
`/srv/fdmr-compute/research/gate-current-followup-20261206x` on `bay-model`.
Source scripts use the preceding audited `parse_usgs.py`, preserved byte-for-byte
in the evidence. A fresh directory needs `source/plan.json`, the scripts, the
original February ZIP and the exact retained snapshot before `acquire.py`.
`acquire.py` deliberately refuses unreceipted existing model fields. Subsequent
commands are `run.py ROOT`, `score.py ROOT`, `check.py ROOT` and
`check_originals.py ROOT`. Original URLs, SHA256 values and bytes are in
`source-receipts.json`.

Every compute stage ran sequentially in `fdmr-research-hour.slice`, with
`EnvironmentFile=/etc/fdmr-research.env`, CPU quota 2, memory maximum 4 GiB,
zero swap and one numerical thread. `resource-receipts.txt` records actual
systemd states, resource limits and usage. No production run, deployment,
external message or solver change was performed. The first extraction's strict
JSON serialization failure and exact failed source hashes are preserved in
`retained-failure.json`; five old-snapshot cells need explicit null predictions
at new brackets. The supported masks and numeric operator did not change.
