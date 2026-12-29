# Offline replay

This is a self-contained study folder within a matching Sturgeon 2.1.3 source tree. It does not require a live runner. Start with a clean scratch copy. Commands below write only this copy and a separate cache. Keep the source records untouched.

## Public checks

Run `python -B verify_flume.py public` from this directory to check all published file digests, independently of the original document, model dependencies or Python packages. The [ledger](receipts.json) covers every study file except itself. Changes in line endings change file hashes.

## Source and dependencies

Use Python 3.13.5 with NumPy 2.5.5, SciPy 1.18.1, pypdf 7.2.0, requests 2.34.2 and this repository's Python packages and native fdmr_py extension. Check [receipts](receipts.json) for the original binary and source hashes. A locally rebuilt native library may have different bytes. That is an environment difference even if the computed results agree. The original drawing check used pypdfium2 5.16.1 only for inspecting selected pages. Replays use the scanned document's embedded text.

Set `PYTHONPATH` to the repository's Python directory and the directory holding fdmr_py. Set `OPENBLAS_NUM_THREADS`, `OMP_NUM_THREADS`, `MKL_NUM_THREADS` and `RAYON_NUM_THREADS` to one. Set `SCR` to a separate, writable cache directory. Use unoptimized Python so all assertions run. Restore the local wark.bin and wark.receipt from the archived laboratory inputs. Only hashes, provenance and aggregate statistics are redistributed. The [receipt](source-wark.json) links to the [university document](https://theses.gla.ac.uk/75709/1/13818426.pdf).

If the local archive is unavailable, a separate authorized retrieval of the identical university file suffices. With the original source receipt present and a fresh empty cache, `python -B flume_archives.py wark` retrieves it, requires a matching digest, retains the original receipt and logs the new retrieval separately. A different scan or revised optical text needs a new audit. Disable networking before the replay. Do not call the optional French catalogue. The original maintenance response supplied no observations.

## Verification order

First run `python -B verify_flume.py input` to verify the separate source, public files and project dependencies. In a clean working copy with the same environment, run the following steps in order.

```sh
python -B flume_archives.py wark
python -B flume_measurements.py
python -B flume_checks.py
python -B flume_bench.py compare
python -B flume_bench.py stress
python -B flume_join.py
python -B flume_waterline.py
python -B flume_surface.py
python -B flume_stability.py
python -B flume_guard.py
python -B flume_newcastle.py
python -B flume_darcy.py
python -B flume_bay_audit.py
python -B verify_flume.py all
```

The sensitivity and calibration bootstrap rerun the full physical comparisons. Leave the original receipts in place. The final command checks the newly produced files against their recorded digests and the original environment. A digest disagreement requires inspecting the numerical differences. It is not grounds to regenerate the original checksums.

## Rectangular sections

The [proposed patch](constant-width.patch.txt) is plain unified diff against the original channel.py. Inspect it and its [tests](flume_guard.py) before considering any change. The study itself never applies this patch to the package. The [study copy](flume_guarded_fit.py) uses the existing hinge and information criterion, with a guarded constant-target diagnostic. Both the production source hash and the candidate syntax are checked. The original crash requires a hinge accepted on a constant response and a zero variance denominator. Some near-identical synthetic fits remain single curves because slope sign and support determine eligibility upstream of the diagnostic.
