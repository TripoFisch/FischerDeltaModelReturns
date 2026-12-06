# Reproduce from notebook downloads

No repository checkout, sibling experiment, native extension or network request
is needed to reproduce the 48 fixed-carrier controls. Use Python with NumPy.
Download the files linked by this notebook entry and arrange them as follows;
if the browser adds `.txt` to Python downloads, remove that final suffix.

```text
gate-transport-candidate/
  reproduce.py
  compare.py
  score.py
  audit.py
  plan.json
  test_score.py
  test_audit.py
  test_compare.py
  evidence/
    matrix-a/
      manifest.json
      archive.json
      raw-manifest.json
      comparison.json
      prior-returned-manifest.json
      returned.tar.gz.part001.gz
      returned.tar.gz.part002.gz
      returned.tar.gz.part003.gz
      returned.tar.gz.part004.gz
      returned.tar.gz.part005.gz
```

Run `python reproduce.py` from this folder. It verifies source and fragment
hashes, reconstructs and verifies all 288 raw files in a temporary directory,
reruns the complete independent scorer and transfer audit, and compares every
retained report value. Allow about 400 MB of temporary disk space. Pass
`--temporary-parent PATH` to choose that location. It does not overwrite evidence.

This exact layout was tested in a clean folder outside either checkout. The
receipt is `evidence/matrix-a/download-only-reproduction.json`. The 24 Python
tests can also run with `python -m pytest --import-mode=importlib` if pytest is
installed. Native source archives and execution logs are additional provenance,
not dependencies of this offline reproduction.

The later coupled phase has separate source, plan and evidence; it is not part
of this fixed-carrier reproduction command.


## Complete coupled reproduction

For the coupled audit, assemble this additional tree, preserving each linked
filename (remove only a browser-added `.txt` suffix from Python downloads):

```text
reproduce_coupled.py
evidence/coupled-a/manifest.json
evidence/coupled-a/coupled-a-source.tar.gz
evidence/coupled-a/archive.json
evidence/coupled-a/returned.tar.xz.part001.gz ... part094.gz
evidence/coupled-a/analysis/manifest.json
evidence/coupled-a/analysis/coupled_sensitivity.py
```

Run `python reproduce_coupled.py --temporary-parent PATH_WITH_2_GB_FREE`.
Only NumPy and Python are required. The source archive includes the exact prior
independent budget auditor, original plans and baseline manifest; the returned
archive includes all 94 histories, complete comparison/sensitivity reports and
the original NPZ exceptions needed to prove baseline identity. No sibling
package, native binary, checkout, service or network is used. Source/member and
fragment hashes are checked before scoring. Evidence is never overwritten.


For the additional post-outcome unit-separated report, also download
`decompose_coupled.py` and `evidence/coupled-a/component-sensitivity.json` beside
the same coupled tree. Run `python decompose_coupled.py --check
evidence/coupled-a/component-sensitivity.json --temporary-parent PATH`.
This read-only check keeps owners, port directions and physical units separate.


The actual generated notebook closure was tested separately from the earlier
manually assembled package tree. `evidence/generated-download-reproduction.json`
records the exact generated manifest hash, all 165 URLs/hashes and the three
successful read-only commands. `verify_generated_download.py NOTEBOOK_DIRECTORY
NEW_DOWNLOAD_DIRECTORY --receipt NEW_RECEIPT` repeats that check against a local
copy of the generated public notebook without consulting source-checkout files.
