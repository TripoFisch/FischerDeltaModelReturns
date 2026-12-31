Use the original private December snapshot from river-offset. The earlier paired records and offset trajectories must match the pinned digests. The original issue headers, file size, SHA-256 and filesystem clocks are verified before use.

Set PYTHONPATH to the repository python directory, tools/validation and these directories under tools/validation ending in _20261231. Use the ordinary runner environment with NumPy.

- river_wave_consensus
- river_offset
- river_guidance
- river_response
- river_memory
- salt_vintage
- salt_provenance

Run these in a new directory with paths to the archived agency files, the earlier study outputs and the matching read-only observation snapshot.

```sh
q=tools/validation/river_wave_consensus_20261231
python -m pytest -q "$q/test_waves.py"
python "$q/waves.py" "$store/cnrfc-issues" "$work/agency2/paired.jsonl" "$work/offset/offset.jsonl" "$scratch"
python "$q/evaluate.py" "$scratch" "$store/fdmr.sqlite" tools/validation/river_offset_20261231/stations.csv
```

Read exact for all matched pairs and latest for the last eligible start at each distinct measurement within each block. The completed shared window excludes partial provider forecasts. The protection checks use the same block definitions as river-offset. The warnings in checks.json list each station error exceeding the change control by more than 10 percent. The travel interval includes the central estimate as well as values six hours before and after. A missing complete interval gives the unchanged control. All three candidates return to the control past the older forecast's support.
