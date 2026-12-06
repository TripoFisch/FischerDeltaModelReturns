# Reproduce from the notebook downloads

This packaging follow-up makes all 58 frozen package files and their original
manifest available through the notebook. It changes no scientific source,
result, original README or frozen manifest.

1. Download `public-downloads.json` and `restore_public_downloads.py` from this
   entry. The notebook presents Python as `.py.txt`; save the latter as
   `restore_public_downloads.py`.
2. Copy the directory URL containing the notebook's `index.html`, ending in
   `/lab-notebook/`, and restore the package:

   ```text
   python restore_public_downloads.py public-downloads.json restored-package --base-url YOUR_NOTEBOOK_DIRECTORY_URL
   ```

3. The helper verifies every download and reconstructed original against
   SHA-256 and byte count, then checks all 58 files against the unchanged
   manifest. It refuses to overwrite different existing files. It does not
   execute the scientific audit. With NumPy, SciPy, h5py and Shapely installed,
   run the original offline reproduction:

   ```text
   python restored-package/reproduce.py
   ```

For an already downloaded notebook tree, replace `--base-url URL` with
`--downloads DIRECTORY`; that directory must contain the notebook's
`evidence/<hash>/...` layout. The helper needs only the Python standard library.

The four raw provider fragments and the static NetCDF mask have ordinary gzip
wrappers so the notebook can serve them. Decompress each wrapper once to obtain
the exact original fragment or `.nc` file. The original reproduction then
concatenates the four fragments in manifest order; do not concatenate the outer
gzip wrappers. The two `.mjs.txt` downloads are byte-identical copies: restore
their original `.mjs` filenames. Other source files displayed as `.txt` by the
notebook also retain their exact original bytes. `public-downloads.json` records
every original path, download path, transformation, byte count and hash.

The immutable manifest SHA-256 remains
`5b45b66cb1842cbd73ced7ff68025aab23932c56baa21208bb87a5eb2520938f`.
Every individual notebook download is below 8 MB. The verification receipt
records a local reconstruction from the same public download layout; no model
or scientific experiment was rerun for this packaging change.
