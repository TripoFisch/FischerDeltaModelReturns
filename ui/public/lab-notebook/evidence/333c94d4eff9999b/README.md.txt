# Gate ADCP: full decode, clock audit and conditional historical comparison

All 59 USGS ASCII files have been decoded and independently traversed. A separately
frozen February 2017 snapshot comparison uses actual historical native SFBOFS:
9,858 supported depth-bin pairs give vector RMSE **0.684224 m/s**, versus
**1.196634 m/s** for zero current. This is a conditional ten-minute diagnostic,
not an accepted same-averaging-interval benchmark or evidence of forecast gain.
The deeper profile-balanced comparison is worse than zero; see [RESULTS.md](RESULTS.md).

No production ingestion, current correction, solver default or deployment is
changed by this directory. Contemporary CDIP current data remain excluded under
the previous provider-bad QC decision.

## Reproduce the public evidence

The public receipt and scalar arithmetic require only Python's standard library:

Download `gate-adcp-evidence.tar.gz` and verify its checksum in
`delivery-manifest.json`; extract the `gate_adcp_benchmark/` directory. The bundle
includes all code and compact evidence. Inside an extracted bundle, run
`python reproduce.py`; inside the repository use:

```sh
python tools/validation/gate_adcp_benchmark/reproduce.py
```

The tests require NumPy; the full native source-file reader also requires SciPy
for this historical netCDF classic file (h5py supports the alternative reader).

```sh
python -m pytest --import-mode=importlib tools/validation/gate_adcp_benchmark -q
```

The reported run passed 15 tests, a second traversal of all 59 original ASCII
members, 32,602 independent scalar support/operator/score checks and 43,848
independent checks against original native/ASCII values. The scalar public check
does not reimplement the complete native file extraction; that was checked
separately on compute against the retained original file. It reproduces every
reported comparator, depth panel, quality panel and equal-profile metric.

For a complete source rerun, obtain the original ZIPs from the exact URLs and
hashes in `evidence/usgs-download-receipt.json`, then run:

```sh
python parse_usgs.py --source ORIGINALS --output EVIDENCE
python independent_check.py ORIGINALS EVIDENCE
python audit_clocks.py ORIGINALS EVIDENCE
python snapshot.py RESEARCH_ROOT
python check_snapshot_originals.py RESEARCH_ROOT
```

Here `RESEARCH_ROOT` contains `originals/` and `evidence/`. The snapshot script
retrieves one explicitly named 55,391,676-byte historical source file, or verifies
and reuses its retained receipt. Do not substitute present-day forcing. Source
acquisition probes are listed in the four `requests*.json` files. `build_report.py`
rebuilds the compact campaign, primary-table and catalog inventories from retained
metadata. `run.sh` and `verify.sh` record the compute-side commands; they contain
the isolated research path used for this execution.

## Method and retained support

`plan.json` was frozen before full parsing. Its SHA-256 is
`138fde0b65e9c770abecf8808c00aac1ea84b1e8cabc74bb9dd54239e65ffbe2`.
`snapshot-plan.json` was frozen after the data/clock audit but before retrieving
model currents or scoring. Its SHA-256 is
`9faab7955e9d822de6254b9542c2e1e426c1d6f7490cd5e2214fd566a5246777`.

The decoder retains every original numerical row while yielding one ensemble at
a time. It handles repeated file sections, raw sample clocks, averaging counts,
BT/GGA/VTG/NONE reference, navigation and reference velocities, heading,
pitch/roll/temperature, beam depths, cell intervals, backscatter, percent-good,
and measured/estimated discharge components. For metric exports, water/reference
velocity is cm/s while depth/navigation distance is m and navigation velocity is
m/s; those distinctions are tested. Source sentinels become missing values only
in normalized fields and remain present in original rows. Omitted columns fail
with a file/line error instead of shifting fields.

Depth is below the moving surface, not a fixed-datum bed elevation. Discharge
leader rows are cumulative in these exports; final values remain separate for
each concatenated section. The earlier row-statistic sums were explicitly
removed after independent bin-increment checks established this. Summing those
leader rows would be physically wrong. Raw discharge is not the paper's later
interpolated/integrated product.

The snapshot uses the containing historical native triangle, its face velocity,
and overlap of model sigma layers with each 0.5 m observed cell. Node depths and
water levels determine moving-surface layer interfaces. It requires complete
depth support, finite values and wet native cells/nodes. It never relocates a
point, fills an observation, extrapolates a bed/surface value, fits a phase or
adjusts a coefficient. Native 0–360 longitude is normalized to -180–180; the
source's capitalized `Northward_sea_water_velocity` metadata is retained and
reconciled with its agreeing long name.

## Execution and publication

Heavy work ran on `bay-model` in
`/srv/fdmr-compute/research/gate-adcp-20261206t`, inside
`fdmr-research-hour.slice`, with `/etc/fdmr-research.env`, 2 CPU maximum, 4 GiB
maximum, no swap and one numerical thread. The full parser/independent scan and
initial metadata acquisition consumed 45.685 CPU seconds and peaked at 100.9 MiB.
Original ZIPs and the native model file remain on compute. Public evidence files
are individually below 8 MB; all source hashes, failures, raw metadata and compact
paired source profiles are retained. First parser failures exposed repeated
headers; snapshot metadata/longitude refusals are also retained. These are
development repairs, not post-score mask changes.

Primary sources are the [USGS release](https://doi.org/10.5066/F7639P1N),
[original-author paper and appendix](https://link.springer.com/article/10.1007/s12237-021-00929-y),
and [NCEI OFS archive](https://www.ncei.noaa.gov/products/weather-climate-models/co-ops-operational-forecast).

Next useful work is to establish original acquisition/averaging support and
geographic realization, resolve section identities and June clock defects, then
freeze a multi-hour, multi-transect comparison with bracketing historical fields.
This short spring-tide segment cannot establish spring-neap, campaign or forecast skill.
