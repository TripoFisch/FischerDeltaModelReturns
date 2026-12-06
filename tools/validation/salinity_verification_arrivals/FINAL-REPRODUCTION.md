# Final T11 notebook-only reproduction

This is the final guide. The older DOWNLOAD-REPRODUCTION.md and its entrypoints remain frozen for earlier vintages. For T11, download these three links from the canonical notebook into one new directory:

- reproduction-T11.tar.gz
- reproduction-T11.json
- download_reproduce_final.py

With Python and NumPy installed, run:

```sh
python download_reproduce_final.py --archive reproduction-T11.tar.gz --receipt reproduction-T11.json --out reconstructed
```

The output directory must not already exist. This verifies all hashes, reconstructs 274 files and runs reproduce_final.py, passing 245,831 independent scalar checks without checkout files or network access. The T11 archive SHA256 is 4ba63bb74b7b8aede9eb667669c26a82e8ac6a17019f407ab4053f73af3212ef.

From a repository checkout, run:

```sh
python tools/validation/salinity_verification_arrivals/reproduce_final.py
python -m unittest discover -s tools/validation/salinity_verification_arrivals -p test_full_audit_v2.py -v
```

Original reproduce.py still verifies only T06 through T10. Both earlier T11 failed audit attempts are retained; the final auditors preserve the published strict-positive harm rows and explicitly record numerical ties. No score, threshold, observation or forecast changed. The dated STATUS-T11.md and this guide supersede historical pending-language in the immutable initial README.
