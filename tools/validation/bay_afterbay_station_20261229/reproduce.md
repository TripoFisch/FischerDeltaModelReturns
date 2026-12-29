# Rechecking the station catalog

From this directory run `python -B verify_final.py public` to check the evidence inventory and signed plan text. The public test needs only Python's standard library.

The historical API body and receipt are held separately. The exact hashes are listed in [evaluated.json](evaluated.json). Use the matching release code and installed versions from receipts.json. Set SCR to an isolated directory containing the archived metadata.bin and metadata.receipt files. Use a disposable checkout from this study folder, without network access.

```sh
python -B verify_final.py all
python -B af_request.py check
python -B af_request.py summarize
python -B verify_final.py all
```

The source is [USGS public water data](https://api.waterdata.usgs.gov/ogcapi/v0/collections/time-series-metadata). Measurements may be added or revised later. A fresh response cannot reproduce an earlier absence. The original acquisition is disabled outside the assigned window. Do not run pre, collect or end during replay.
