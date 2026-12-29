# Repeat the storage and shallow-path experiment

## Verify the compact record

Run `python quickcheck.py` from this directory with standard Python and assertions enabled. The [audit](quickcheck.py) checks the frozen manifests, individual peak discharges, momentum across each peak opening, adjacent water balances, quality panels, acceptance decisions and the follow-up scores. Its original output is in [checks.txt](checks.txt). The [source index](sources.json) and [private bundle index](bundle.json) give the receipts and file digests. No full agency time series or per-face trace enters this repository.

The private bundle contains generated terrain assignments and the saved warm-up and scored speed, peak time and duration arrays for each experiment. Keep these files outside a clean replay. They can be useful for additional investigation without rerunning all pressure solves. No field observations are generated from them.

## Restore the original inputs in a separate research tree

Use the same Sturgeon 2.1.3 research environment as in the [Dutch tide](../bay_dutch_20261229/reproduce.md), [Zeeland grid](../bay_zeeland_20261229/reproduce.md) and [earlier transfer](../bay_scheldt_20261229/reproduce.md) studies. Set ROOT to the copied model repository, DUTCH and ZEELAND to their source directories and NLD and CORRIDOR to the corresponding private `dutch` and `zeeland` directories. Keep the committed donor evidence, private 20 m survey, generated 3 m geometry at both spacings and development gauge files intact. The earlier transfer expects its own receipts, with unaltered October responses inside a private `scheldt/lab/reserved` folder. That folder's grandparent, `scheldt`, must be beside the new private run directory named `inlet`. No downloads are part of the new study.

Keep a second, empty copy of this experiment with the same basename, `bay_inlet_20261229`. Put only the original scripts, plan files and frozen SHA-256 manifests there. Use original LF line endings. Set ST to a fresh private directory named `inlet`. A new run should generate its own outputs. The committed digests intentionally stop a replay if intermediate results differ. Report the first difference and its cause before further comparisons. Comparing a new implementation requires an independent experiment record and new manifests.

```sh
export PYTHONPATH="$PWD:$ZEELAND:$DUTCH:$ROOT/python:$PYTHONPATH"
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 RAYON_NUM_THREADS=1
export MPLCONFIGDIR="$ST/mpl" PYTHONDONTWRITEBYTECODE=1
mkdir -p "$ST/lab" "$ST/research" "$ST/mpl"
python original.py
for dx in 200 100
do
    python peaks.py continuous "$dx"
    python peaks.py pia "$dx"
done
python paths.py
python submerged.py
python banks.py
python communication.py check lag lateral
python owner_display.py
```

The first [map](owners.png) had long inset headings. The display-only second [map](shore.png) requires exactly the same numerical survey report. At this point `python saddles.py` is **expected to stop** at the dry-limit assertion. Keep that outcome. Its cause and the separately registered in-range equality test appear in [below.json](below.json). The follow-up program wraps the original model and only changes out-of-range dry interpolation.

```sh
python throats.py prepare run
python drylimit.py prepare run
python coupled.py check crosslag crossopen
python carry.py check instant crosslag
python carry.py storm review
python quickcheck.py
```

The October trial was specified after the original joint treatment passed development and before reviewing its faster alternative. Its treatment and fixed source identities appear in [repeat.sha256](repeat.sha256). The [other transfer window](../bay_scheldt_20261229/decision.json) remains excluded. For a matched replay, keep the 300 s step during development and October. The final repeat alone uses a 150 s step on Storm Pia. All numerical work used one CPU and at most 3 GiB per job on the designated local research guest.
