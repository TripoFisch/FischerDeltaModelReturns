# Reproduce the historical Green–Duwamish reconstruction

Run `python -B verify_dye.py public` in this directory for an offline public-file and receipt check with the standard library. Use unmodified LF files. [The first receipt](pre.json) includes the source ledger, observations, synthetic checks, all plans and both dates' methods. [The second](chosen.json) closes the first date before evaluating the second. [The third](evaluated.json) checks both. [The final receipt](receipts.json) also covers explanatory materials.

The [Caltech study's instructions](../bay_fischer_lab_20261229/reproduce.md) describe the native Sturgeon extension, numerical environment and private copy of the original Caltech scan. Use the same Python 3.13.5 and package versions. The archived compiled extension is required only for the exact binary identity check. Keep FCRAW set to the directory containing `laboratory.pdf` from that study. The numerical analysis uses the retained transcriptions. A private scan check requires the pinned digest even if the input drawings have already been read. SCR is an empty scratch directory. Set PYTHONPATH to include the project build with fdmr_py.

Run the following steps inside a disposable copy of the repository in the original directory structure. They overwrite generated comparisons in that disposable directory only. Keep the original receipts and date stamps. All numerical tasks run single-threaded.

```sh
export FC="$(cd ../bay_fischer_lab_20261229 && pwd)"
export PYTHONPATH="$FC:$PYTHONPATH"
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 RAYON_NUM_THREADS=1
python -B verify_dye.py input
python -B gd_source.py
python -B gd_transport.py
python -B gd_lock.py check
python -B gd_score.py aug
python -B gd_lock.py selected
python -B gd_score.py sep
python -B gd_lock.py complete
python -B gd_balance.py run
python -B gd_balance.py verify
python -B gd_gaps.py run
python -B gd_gaps.py verify
python -B verify_dye.py all
```

Compare all numerical files with the originals. [The follow-up](follow.json) was registered separately after both dates. Its projection and holdout results use [a fourth comparison receipt](checked.json). [The tide test](wave.json) adds a [final numerical comparison](tide.json) with its own predeclared support. These results stay developmental. The software receipt records strict environment checks for a matched native build. A separately compiled extension can have a different binary digest. A numerical comparison with a separate build should disclose this difference. The native source dependencies are pinned independently of the compiled artifact.
