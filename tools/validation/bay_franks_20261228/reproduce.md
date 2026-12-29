# Rebuild the Franks Tract experiments

Start with the repository containing these local records. The base model is Sturgeon 2.1.3 at d4fb95abab589f11f09d7b3989f2552fe0bf83df. All model calculations ran in isolated, bounded tasks on the research guest. Reproduction of the archived paired comparisons requires Python and NumPy. Set FR to this directory and VAL to its parent. Run from FR.

```sh
export PYTHONPATH="$VAL/bay_exchange_20261228:$PYTHONPATH"
python audit.py --check
python score.py --check
python fronts.py --check
python validate.py --additional --check
python validate.py --check
python august.py --check
python history_scores.py --check
python native_scores.py --check
python tables.py --check
python gaps.py --check
python -m pytest -q test_tract.py
```

Use [the earlier replay environment](../bay_fork_pressure_20261228/README.md) for complete regeneration on the research machine. Keep the protected validation files closed. Start a fresh, private scratch copy. The frozen historical files and gauge database are not included. See [the original input hashes](../bay_exchange_20261228/inputs.json), [the Holland receipts](../bay_exchange_20261228/gradient-inputs.json) and each additional start's inputs JSON here. Only load a temporary cache made by the same run, from its own private directory.

1. Build fdmr-py from the release in offline mode. Use its native module and the repository Python path. Add bay_fork_pressure_20261228, bay_channel_shapes_20261228 and bay_tidal_flux_20261228 below VAL to the import path along with bay_exchange_20261228. Pin numerical worker threads to one. The retained hashes use the original line endings.
2. For the map, place the [archive and DWR data](../bay_channel_shapes_20261228/receipts.json) in input/extract.zip and input/dem.zip, plus regions/sf-bay-delta/pool_water.json in input. Run map_tract.py from the scratch parent of input. The code checks all three hashes. Mapped samples and the elevation crop are in terrain.npz. Install the versions listed in receipts.json for plotting.
3. Keep each issue in a separate folder. Use make_fields.py from bay_fork_pressure_20261228 with package frozen-20261204 and sep03, oct03 or nov02. Use nov19-frozen for nov19. Run additional.py with the frozen-20261204 path and aug19 or oct18. These are own-water runs that restart with seven days of hydraulic warmup. Supply the private directories by absolute path. Each command takes PACKAGE then CASE.
4. Build the instrumented package in two empty directories with group_limiter.py PROJECT_PYTHON LIMITER from bay_channel_shapes_20261228 and instrument.py LIMITER INSTRUMENTED from here. Prepend INSTRUMENTED to the import path for capture.py only. The earlier helper checks the original transport hash. The second checks its grouped copy. Release code is unchanged.


5. From each issue folder, run capture.py CASE with these arguments after the case name. For the original four run mixed reference neutral separate lower loop west west_split history history_split. For the two additional dates run reference neutral separate west west_split history history_split after generating the original station list. Verification samples are read only after predictions. The reference arm checks the existing arrays where available. Each issue uses a five-minute water record and an exact 15-minute scoring clock.
6. Restore the released Python package path without any instrumented files. From the same case folders run bare.py CASE native prior short. This uses the original transport solver. The portable calculation accepts arbitrary supported pools with a single mixed tracer inventory and a set of connected channel ends. The comparison here is limited to Franks Tract. Run the score checks above without --check in a scratch copy to regenerate the tables. Run chart.py with Pillow for the comparison figure.

Each NPZ with predictions contains target timestamps t in UTC seconds and conductivity y by station. The observed file holds the station order, measurements and the last available measurement no more than six hours old at issue. All arrays exclude the issue itself. Mixed contains only the original eleven columns. In its ports array the four values are entering volume, entering tracer, leaving volume and leaving tracer. The balance array records old and new volume, old and new tracer content and lateral water and tracer. Split traces give both sector concentrations, signed volume eastward and the extra two-way exchanged volume per step.

The historical preflight hashes predate formatting and the extensions to the scorer for unpartitioned comparisons. The first combined scoring check requested a split-only statistic from the single-store western control. We limited that check to partitioned runs and recalculated all scores. The final receipt hashes cover the retained source. The original registration texts are unchanged. No observations or response criteria were changed.

