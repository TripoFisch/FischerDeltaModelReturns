# Reproducing the Dutch experiments

## Check published numbers offline

In a clean study directory with the checked-in line endings, use Python and NumPy.

```sh
python quickcheck.py
python check_convergence.py
```

[The first audit](quickcheck.py) checks the three primary file locks, archived evidence hashes, the independent harmonic reconstruction and all 2,652 paired station panels. The second checks every tolerance case. Outputs are [main checks](checks.txt) and [precision checks](precision-checks.txt). All CPU-intensive computations were run on the local research guest with one compute core and a 3 GiB memory cap. There is no live service dependency for the audit.

[Station terms](station-terms.npz) stores four numbers per group, sample count, signed sum, absolute sum and squared sum of the residuals in SI units. The slash-separated keys contain calendar and step, case name, station and mask. With error equal to modeled minus measured, RMSE is the square root of the last sum divided by count. Subtract squared mean bias from mean square before taking the root for centered RMSE. [The screening ledger](screen.json) keeps percentage changes with respect to the matching control. Positive average improvement means lower error. Positive station increase means a regression. Never aggregate the overlapping support checks or the two solver steps as new independent observations.

## Inputs and environment

Use a fresh writable copy of this directory for reruns. The files next to the scripts are outputs as well as the published comparison. Keep the original copy intact. The [source index](sources.json) gives the Python and package versions, the individual reports and input identities. Use the same repository revision and its built Saint-Venant Python extension. Values can be checked independently on other builds, but archive byte identity can depend on the build. The 1D [gate](../../../crates/fdmr-math/src/saint_venant/gate.rs) and [network plugin](../../../python/fdmr_plugins/open_network/__init__.py) are in the main repository.

Set ROOT to the absolute repository path. ST is a new private working directory, outside the published tree, with an empty lab subdirectory. These examples assume a Linux shell and an existing model environment.

```sh
export PYTHONPATH="$ROOT/python:$PYTHONPATH"
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 RAYON_NUM_THREADS=1
mkdir -p "$ST/lab"
python -c "import fdmr_py, fdmr_adapters, fdmr_plugins, scipy"
```

## Physical studies

The physical experiments can be evaluated without the original PDFs using the checked-in digitization, axis definitions and code. These scripts produce the [six coefficient pairs](completion.json), [aperture response](aperture.json) and [Rijnmond harmonic errors](europoort.json).

```sh
python geometry.py
python aperture.py
python europoort.py
```

To audit the hand readings, consult [the source and scale guide](archives.md). Download only the three listed public PDFs under their names z88.pdf, pub249.pdf and pub254.pdf in the private lab directory. Check their SHA-256 identities. For fresh receipt generation use [volume.py](volume.py) with z88 and [controlpapers.py](controlpapers.py) with pub249 and pub254 in another blank working directory containing only those scripts and [catalog.py](catalog.py). They reject existing files. Do not overwrite the retrieved evidence, and do not bypass certificate checks. The historical catalog failure may not recur. The original scans have not been redistributed.

```sh
python pages.py inventory z88
python pages.py inventory pub249
python pages.py image z88 19 2
python pages.py image z88 64 2
python pages.py image pub249 27 2
```

Use the calibration in [aperture-contract.md](aperture-contract.md) and [europoort-contract.md](europoort-contract.md), with the [M1000 mark centers](aperture-marks.json) and [Europoort mark centers](europoort-marks.json). Check the [physical coefficient transcription](geometry.py) against Z88 Table 8.5. The plot points are approximate. The laboratory settings were limited to those independently documented in the cited reports.

## Exact modern replays

A full Sturgeon rerun requires the existing read-only RWS archive used for the [earlier replay](../scorecard_20261225/zeeland.py). Its exact unchecked and checked observation revisions may be unavailable from a later API request. The public evidence does not include those raw streams. If the original archive is missing, use the audit above and do not claim identical full replay support. The [input ledger](replay-inputs.json) lists all metadata and digests. No target series was filled for the exact scores.

When DATA points at the approved static archive with obs.sqlite and its more subdirectory, extract only the four selected streams. No other stations are needed.

```sh
python extract.py "$DATA" "$ST/lab"
for site in oosterschelde.roompotsluis.buiten oosterschelde.roompotsluis.binnen stavenisse marollegat
do
    cp "$DATA/more/pia_${site}_meting.json" "$ST/lab/"
done
```

Compare the SHA-256 values in the new private lab/sources.json to the rws section of [the input ledger](replay-inputs.json) before computing. The [reader](zeedata.py) checks each local file against the private index. The original measured files stay read-only.

```sh
python runzeeland.py control
python runzeeland.py barriers
python summarize.py
python convergence.py
python figures.py
```

The [runner](runzeeland.py) stops if reproducing the prior interpolated scores fails by 0.1 mm or more. [The component](zeenetwork.py) reuses the original solver. [The gate alternatives](barrier.py) use only modeled states and structural parameters. [The clock masks](zeescore.py) distinguish each developmental check. [The summary](summarize.py) reads the modeled traces from the private working directory and constructs grouped residual sums. [The convergence test](convergence.py) runs 30 additional comparisons with fixed 300 s steps. [The charts](figures.py) can be remade directly from the evidence without raw observations.

The original private model-only archive dutch-trajectory.tar.gz contains 78 files, with each hash and array name in [model-traces.json](model-traces.json). Its size and SHA-256 are in [sources.json](sources.json). It is optional. A new solver run builds the traces from scratch. They contain model levels, simulated gate discharge, closure flags and UTC times only. Internal counts include overlapping windows and do not increase the sample size.

## Frozen inputs

- [Main registration lock](locked.sha256) for the original protocols and field replays
- [Aperture lock](tank.sha256) for fixed equations and readings
- [Rotterdam lock](verification.sha256) for the later verification test
- [Precision lock](precision.sha256) for the isolated tolerance question
- [Post-run identities](evidence.sha256) for public reports and audit code

When regenerating packages in a new environment, compare the numerical values separately. Serialized figures or compressed arrays may have different hashes.
