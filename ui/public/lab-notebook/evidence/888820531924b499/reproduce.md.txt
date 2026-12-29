# Reproduce the Caltech comparisons

Run in the study folder. The read-only public integrity check uses only the Python standard library. It verifies local evidence and the first three file chains. The final follow-up files are covered by the public ledger and separately checked in a numerical replay.

```sh
python -B verify_flume.py public
```

Start from a clean copy with LF line endings. The [software receipt](receipts.json) records the numerical environment and native binary checksum. The comparison used Python 3.13.5, NumPy 2.5.5, SciPy 1.18.1, requests 2.34.2, pypdfium2 5.16.1, Pillow 13.0.0, rustc 1.100.1 and the existing Sturgeon native Python extension. A new local build can compute comparisons but its binary hash will generally differ. Use a matched archived build for the strict environment check. Keep numerical libraries single-threaded.

The archive is identified in [source.json](source.json). Set SCR to a new writable absolute directory outside the checkout. Supply [the original PDF](https://thesis.caltech.edu/9180/01/Fischer_hb_1966.pdf) as `laboratory.pdf` or run the following once with an empty SCR and internet access. This is a 54,287,375-byte download. Repository metadata can change independently of the scan.

```sh
python -B fc_fetch.py acquire
python -B verify_flume.py input
```

The recorded preliminary download stopped at a size limit. The acquisition receipt records the later successful full transfer. Keep the original receipt. Do not restamp it during reproduction. To inspect the source privately, `fc_inspect.open_archive` checks the PDF checksum and returns the document. Page references, crop coordinates and the limitations of manual measurements are in [methods](methods.md) and [strip integration](strips.md). The numerical tests consume the retained transcription, not automated OCR.

Run the commands below in a disposable copy of this directory in the same repository hierarchy. Set PYTHONPATH to include the native Sturgeon build as in the project build process. The original project sources are read only. The Rust comparison compiles three isolated modules in a temporary folder inside SCR, with one test thread. It never patches a source file in the checkout.

```sh
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 RAYON_NUM_THREADS=1
python -B fc_data.py
python -B fc_repeat.py
python -B fc_variance.py
python -B fc_probe.py
python -B fc_syn.py
python -B fc_cutoff.py
python -B fc_lock.py check
python -B fc_theory.py
python -B fc_section.py
python -B fc_lock.py selected
python -B fc_native.py
python -B fc_waves.py
python -B fc_audit.py
python -B fc_lock.py complete
python -B fc_follow.py test
python -B fc_follow.py verify
python -B verify_flume.py all
```

The numerical lock steps verify the recorded timestamps and checksums without changing them. [Pre](pre.json) precedes new coefficient scores. [Chosen](chosen.json) closes those results before passage simulations. The pulse comparisons were already specified and no coefficients were chosen by those scores. [Evaluated](evaluated.json) closes the first set. [Follow](follow.json) and [checked](checked.json) cover the newly registered mixture, clock and numerical sensitivities. The public package has no compiled program, raw scan, extracted pages or personal directories.

