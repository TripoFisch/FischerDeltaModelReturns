# Repeating the three-inlet transfer

## Check existing evidence without the gauges

From this directory with Python and NumPy run `python quickcheck.py`. Keep the original LF line endings. See [expected output](checks.txt), [decisions for both periods](decision.json) and [the October daily sums](moments-autumn.npz). Array names combine the step in seconds and a scenario. Dimensions are station, quality panel, UTC day since scoring began and moment. The moments are count, sum of signed error, sum of absolute error and sum of squared error, in metres and metres squared. The rightmost endpoint belongs to day fourteen. Each lead day is counted once per panel. Do not add overlapping panels.

The registered manifest [freeze.sha256](freeze.sha256) was checked immediately before the two periods were opened. Every source module in this study belongs to that manifest. Additional human-readable reports appeared after the scores. The archive names and SHA-256 checks are in [bundle.json](bundle.json). Public reports omit the underlying agency time series.

## Hydraulic reproduction

Use a separate clean study tree and the original environment of the [branch development guide](../bay_zeeland_20261229/reproduce.md). Restore the original deployment revision’s native modules and Python sources, with NumPy and SciPy. Use the unchanged surveys, regional geometry, barrier definitions and assignment checksums listed in [sources.json](sources.json). Recreate the private channel cell assignment for the three-inlet graph first. Published results can be checked without any separate web request.

Set ROOT to the repository root, VAL to its tools/validation folder, DUTCH to the earlier bay_dutch_20261229 folder, ZEELAND to bay_zeeland_20261229, and CORRIDOR to the private **zeeland** directory containing cells-braid.npz. ST is a separate private directory ending in **scheldt**. Run from a working copy of bay_scheldt_20261229. The original calculation reserved one CPU and 3 GiB on the local research guest.

```sh
export PYTHONPATH="$PWD:$ZEELAND:$DUTCH:$ROOT/python:$PYTHONPATH"
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 RAYON_NUM_THREADS=1
mkdir -p "$ST/lab" "$ST/research"
python seal.py preview
python synthetic.py
```

The synthetic test gives all sites prescribed sine waves with deliberate gaps. It verifies the call interface and the strict and paired counts. It reads no reserved data. For a full replay use the private eight responses in ST/lab/reserved identified by [reserved.json](reserved.json). Alternatively run `python reserve.py` only from an empty working directory with scripts and registration files and no previous receipts. This makes bounded agency requests for the exact named gauges and windows. Do not change the original source tree. Acquisitions can change timestamps, byte order and published values. Any differences should be recorded. A re-acquisition cannot establish a second independent test.

In an exact rerun compare all frozen source, code and input hashes before reading any observed value. In a reconstruction with changed source identities create a separate new lock with `python seal.py freeze` and report all discrepancies. Keep the previous reports, arrays and decisions outside the new output path.

```sh
python seal.py check
python crossing.py
python quickcheck.py
```

The [full-step](models-autumn-300.json) and [half-step](models-autumn-150.json) records include all sites and opening tests. Station quality follows the [previous validator](../bay_zeeland_20261229/validation.py) on a new pair of windows. The spring assertion means the Marollegat adapter series contained no usable water levels. Detailed quality counts are in [qualifiers.json](qualifiers.json). Use the qualifier block from [the prior reproduction guide](../bay_zeeland_20261229/reproduce.md) inside the present study directory with its own ST and request receipts to reproduce these counts.
