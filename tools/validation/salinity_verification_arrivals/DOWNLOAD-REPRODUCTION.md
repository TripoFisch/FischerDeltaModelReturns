# Reproduce from notebook downloads only

The versioned reconstruction archive contains the complete retained verification package, both frozen baseline/forecast data directories and the earlier executed observation normalizer used by the independent audit. It preserves their original names, raw bytes and SHA256 hashes. No repository checkout, native solver, live server, SSH access or provider request is needed. Python 3.10 or later with NumPy installed is sufficient.

Download the archive for the latest included hour, its matching JSON receipt and `download_reproduce.py` from the notebook evidence links. The public source download may be named `download_reproduce.py.txt`; rename that local download to `download_reproduce.py`. Keep the archive and receipt filenames shown in the command below, or adjust the arguments to their downloaded names.

For the T09 record:

```sh
python download_reproduce.py --archive reproduction-T09.tar.gz --receipt reproduction-T09.json --out NEW-reconstruction-T09
```

The helper refuses an existing output directory. It checks the complete archive hash and byte count, then each bounded regular archive member against the embedded manifest. It reconstructs the required relative layout, removes inherited PYTHONPATH from the child process and runs the frozen independent audit from that new directory. It checks all extracted hashes again after the audit and writes `download-reproduction-receipt.json` there. The T06–T09 package reproduces 159,979 scalar checks.

The archive is a verification closure: it reruns raw-observation QA, masks, panels, harms and the comparison arithmetic against already-issued predictions. It does not rerun the physical model or claim to contain its 1.5 GB hydraulic input archive. The frozen prospective source/input receipts and separate original/supplemental baseline provenance remain included.

Later predeclared T10 and T11 bundles will be separate files. Existing bundles and results are never overwritten. Only the capture hours named by each bundle are included; T12 is outside this round. The matching bundle receipt declares its exact scope, input archive hash and member count.
