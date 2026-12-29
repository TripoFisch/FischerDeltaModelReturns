# Checking the historical outlet comparison

In this folder run `python -B verify_final.py public` to compare all study output and plan text to [the evidence inventory](receipts.json). This requires only the Python standard library.

For the numerical replay use the matching checkout and versions from receipts.json. Set SCR to a separate directory with the retained binary daily responses and receipts, AFRAW and VXRAW to two empty directories. The last two paths are used only by the original quota guard. The [original file list](evaluated.json) fixes exact response hashes. Work in a disposable study copy, offline and with assertions enabled.

```sh
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1
python -B verify_final.py all
python -B -W error ah_source.py check
python -B -W error ah_daily.py
python -B -W error ah_flow.py
python -B verify_final.py all
```

The USGS [daily service](https://api.waterdata.usgs.gov/ogcapi/v0/collections/daily) can revise published records. Never assume a newly retrieved body equals the dated original. The one-time collection and seal actions are excluded from the replay.
