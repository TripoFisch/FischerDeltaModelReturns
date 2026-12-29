# Reproduce the Calcasieu experiment

Run the compact check in this folder on the designated local compute guest with NumPy.

```sh
python quickcheck.py
```

This verifies the six frozen manifests, compares series and recomputes aggregate errors from the two reported head settings. The independent inputs are the [2005 Alviso field survey](../bay_berms_20261229/receipt-survey.json) and [USBR physical experiment](receipt-cs29.json). We did not use station forecasts.

## Full replay

Use a private copy of this folder with its original basename and a fresh working directory named `calcasieu` for private files. Keep the committed reports immutable. Use Python 3 with NumPy, requests, pypdfium2 and the Sturgeon native bindings. Set `ST` to the private directory, `BERMS` to the sibling [Bay gate study](../bay_berms_20261229/README.md) and `SOUTH` to its private directory named `berms`. Include the sibling and Sturgeon Python modules on `PYTHONPATH`. Restrict numerical libraries to one thread.

1. Retain the original plans, scripts, manifests, [retrieval receipt](receipt-cs29.json) and [reference hashes](sources.json). Use the archived inputs after checking [bundle.json](bundle.json). The private archive is `calcasieu-research-archive.tar.gz`, SHA-256 `1d70632a6f1ac0040fa3cccd4d90ab82f86540c28b84b9a50e1602ad51b0f0b5`. Only the PDF in `ST/lab/cs29.pdf` is needed to repeat coordinate extraction. The [public PDF](https://www.usbr.gov/tsc/techreferences/hydraulics_lab/pubs/HL/HL-2006-04.pdf) with the same digest is interchangeable. A new fetch using `lab_source.py cs29` must run in a separate directory without the original receipt. Its retrieval time changes. Verify the file against the original receipt before continuing.
2. In a fresh copy without `learned.json`, run `python fit_first.py` against the original A3W measurements and compare with [the fitted reference](learned.json). Alternatively use that frozen reference directly. The lab analysis does not refit it.
3. Begin without the generated vectors, transfer or torque reports and without a private `laboratory.npz`. The initial `python laboratory.py` is expected to stop on the conflicting angles. Run `python audit_angles.py` for the registered [repair](calcasieu-angles-plan.md). It writes the private arrays and compact audit. Run `python transfer.py` and `python torque.py` in order. Compare results and the manifests using `python quickcheck.py`. Keep assertions enabled.
4. Floating point serialization can differ across runtimes. A digest failure requires a new explicitly labeled replay, never replacement of a frozen reference. The frozen checks and derived aggregates can be inspected without redistribution of page images or individual extracted observations.

The preregistered [source](calcasieu-source-plan.md) and [transfer](calcasieu-scale-plan.md) tests precede decoding. The [coordinate audit](calcasieu-gauge-plan.md) followed visual inspection. The [mechanical alternatives](calcasieu-torque-plan.md) followed the transfer result, using the same observations.
