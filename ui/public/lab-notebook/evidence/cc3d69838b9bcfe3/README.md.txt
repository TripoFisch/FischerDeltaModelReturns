# Recreate the paired flood checks

From the repository root, use Python 3.11 or newer with NumPy. Use a new private directory with sufficient room for the public USGS records. These HTTP calls download measurements only. The original service can revise measurements, so verify the returned file hashes against requests.json before claiming an exact match. Preserve the downloaded files and their local receipts if the current service differs.

```sh
v=tools/validation
a=$v/cache_archive_20261231
g=$v/cache_geometry_20261231
export PYTHONPATH="$a:$g:$v/cache_passage_20261231"
python "$a/test_floods.py"
python "$a/acquire.py" "$private/records"
python "$a/floods.py" "$private/records" "$private/early.json"
python "$g/test_shape.py"
python "$g/visits.py" "$private/surveys"
python "$g/shape.py" "$private/surveys" "$private/geometry.json"
```

The first archive analysis reads only years beginning 2015 through 2019. The other five years have a separate test. Survey coefficients use pre-October 2020 field visits. Survey quality, equipment and the position of field crews along the channel vary. The retrieved channel files do not supply a uniform quality grade.

For the four earlier published events, use the exact frozen station archive from the passage experiment. This step reproduces the earlier scores before calculating the new rising crossings. The private station archive and raw annual files do not belong in the public notebook.

```sh
python "$v/cache_clock_20261231/crossings.py" "$private/fdmr.sqlite" \
    "$v/cache_passage_20261231/result.json" "$private/clock.json"
```

Each event contains the measured and estimated times in hours after the upstream trigger. The first crossing of each individual curve's half-height is called first, the first at the measured half-height is called common, and the last rise to half-height before the largest peak is called near. The peak clock excludes maxima within two hours of either edge. Missing clocks are explicit. Each comparison uses matching clocks and also checks for loss of support. A negative difference means a prediction came early. Absolute volume error is the absolute value of the signed event integral. A separate clipping volume records how much negative outlet flow was removed. Balance applies to the inner numerical scheme before the outlet offset and clipping.
