# Reproduce the Feather replay

Work on a private copy of the archive. The four published NOAA historical ZIPs are available from the linked CNRFC source URLs in the earlier gridley-boundary study. Those inputs can be fetched with fetch_summer.py and a new destination. The remaining private numerical archives stay on the compute server.

Use the repository Python package, tools/validation, and these tools/validation subdirectories on the import path. Prefix each name below with tools/validation in a repository-root shell.

* river_route_20261231
* river_offset_20261231
* river_guidance_20261231
* river_response_20261231
* river_memory_20261231
* salt_vintage_20261231
* salt_provenance_20261231

Run the synthetic checks using test_route.py. From the repository root, these commands assume shell variables pointing to the study directory, the private store, and the private verification scratch area. Keep the preceding issue manifests, numerical files and digest checks intact.

```sh
python "$study/fetch_summer.py" "$work/summer"
python "$study/replay.py" "$work/agency2/paired.jsonl" \
    "$store/cnrfc-issues" "$work/response/family.jsonl" \
    "$work/offset/offset.jsonl" "$store/ledger/sf-bay-delta.sqlite" \
    "$store/fdmr.sqlite" "$work/summer" "$work/route2"
python "$study/assess_route.py" "$work/route2" "$store/fdmr.sqlite"
```

Each output block uses quarter-hour observations, in m³/s. The label winter_dec means December starts only. It is unrelated to the separate protected winter study. The variable block contains only completed starts whose preceding 36-hour release range exceeded the median for the origin group. The standard speed is 1.0. A multiplier of 0.8 shortens travel time, while 1.25 lengthens it.

Gridley occupies cells 11 and 12 depending on registration. The other labels refer to Boyd’s Landing above Star Bend. The with_outlet setup anchors the downstream calculation on a measurement from that station. In withheld, the outlet is absent from the solver and the Yuba enters at its confluence. In background, a preceding-day median residual is added after the withheld calculation. This last diagnostic needs at least 20 exact hourly pairs. It is not the independent outlet check.

May 26 uses retrospective CDEC observations through the six- or twenty-hour cutoff. Gridley has only 704 later quarter hours in this snapshot. The June 9 starts have no available Gridley readings in the preceding four days. The July and August files were revised after their proposed issue times, so neither revision was used. These exclusions invalidate a summer adoption decision. No replacement date was chosen after opening the data.
