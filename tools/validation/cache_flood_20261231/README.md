# Reproduce the transfer and verification checks

First use the instructions and frozen acquisition receipts in cache_archive_20261231/README.md. Use a new folder for results, Python 3.11 or newer and NumPy. The first two studies use an earlier private station file to reproduce four published events. The later verification uses the independent public USGS time series and the registered geometry.

```sh
v=tools/validation
a=$v/cache_archive_20261231
g=$v/cache_geometry_20261231
f=$v/cache_flood_20261231
l=$v/cache_lateral_20261231
z=$v/cache_verify_20261231
export PYTHONPATH="$a:$g:$f:$l:$z:$v/cache_passage_20261231"
python "$f/test_waves.py"
python "$l/test_lateral.py"
python "$f/screen.py" "$private" "$private/fdmr.sqlite" "$out/development.json"
python "$l/areas.py" "$out/areas.json"
python "$l/lateral.py" "$private" "$private/fdmr.sqlite" "$out/areas.json" "$out/water.json"
python "$z/verify.py" "$private" "$out/results.json"
```

The verification script expects the original archive receipt and recorded data hashes. A fresh request has a different retrieval time. Compare its data hashes with requests.json before restoring the original private receipt in a separate reproduction folder. If service revisions have changed any bytes, preserve them as a new sample and leave the registered comparison intact. For the original comparison, run with the frozen files. The public summaries exclude raw time series. The committed geometry and areas files are the measured inputs to these replays.

## Reading the tables

The names in the summary objects combine the sample, number of cells and samples per hour. For example, early_32_1 uses the 32-cell geometry and hourly observations. The summary names ending in events give the detailed paired timing and flow results on that mesh. A missing time indicates an absent crossing or an edge-limited crest. The archive README explains the four clocks.

For the five areas and shapes, fit uses the direct area estimate, manning the constant-width reference, mean the parcel speed, shelf a slow margin and moving a conveying margin. See plan.md for the equations. The sources added in the next experiment leave those transport laws alone. A name starting with cascade uses the two-store route. A name starting with shelf uses the immobile-margin geometry. The second part of the name identifies the source estimate from cache_lateral_20261231/plan.md.

The main comparison is against a 13-hour shift. A second paired comparison under againstCascade uses the two-store route. The nested field fixedMae in that second comparison is the error of the two-store route. A pass requires joint gains under the registered metrics within that sample alone. It never implies a model release. The adjustment volumes and negative-flow clipping are outside the simulated reach. Check these quantities alongside numerical closure.

The verification script checks all registered files before reading the later period. See compatibility.md for the exact arithmetic correction made when the first control reproduction stopped. The prior version of floods.py can be reconstructed by removing the three lines from the hourly branch immediately above the return in clocks. Both source manifests are preserved.
