# From Redding to the ocean, 27 December 2026

These eight experiments test the local Sturgeon 2.1.2 working tree. The control is model revision `511623e1969e0cfd3aa880995c5d1310c82f4379`. The attached text patches capture the tested edits before publication. Generated assets and private infrastructure are excluded. All decisions in this set are local. No release, public service change, new model calibration or rescoring of past forecasts took place.

## What to read

- `watershed.csv` gives 4,518 rows. Filter `sample=complete` to follow the same issued forecasts for all fourteen days. Day 14 is the interval after hour 312 through hour 336 from publication. `regions` uses all available forecasts at each lead and can have different dates from day to day. `model` means the model alone. Each comparator has its own set of matched observations. The station errors are root mean square errors in the listed units. An improvement means strictly lower error. The signed error is forecast minus measurement. Overlapping starts can share measurements.
- `gridley.json` separates a December 25 illustration of the gauge positions and input choices from the actual older forecast errors. Its leave-one-start-out numbers give the smallest and largest changes in error relative to holding the last value across ten omissions. These are sensitivity checks. They do not give confidence intervals.
- `salt.csv` and `range.csv` are short retrospective tests. Use the column `slower` for the candidate in each. The archived estimates called `promoted` supply the control. These labels describe input columns and do not promote any new model. The station and start-group errors include only complete matched blocks.
- `sections.csv` tests static map support across the channel, in metres. `strict.json` and `browsers.json` show what the renderer does on the same geometry. Read `covered` before comparing counts. The “before” positions are unconstrained test markers. Existing regions already applied shoreline constraints in production. The Redding images use the same view and test positions. Mapped water © OpenStreetMap contributors via Protomaps. The separate shoreline comparison uses the region’s CDFW Environmental Sensitivity Index asset.

## Reproduction

Run the following from the parent of the model repository. Use the project Python environment with `model/python` on the module search path. The geographic checks additionally need NumPy, Shapely 2, pmtiles, mapbox-vector-tile and the archived inputs. The browser checks need Playwright, installed Chrome and Edge, and the UI dependencies. Scripts in this folder that write tables should be run in a scratch copy before comparing to the dated evidence.

```sh
D=model/tools/validation/watershed_20261227
python -B "$D/watershed.py"
python -B "$D/salt.py"
python -B "$D/range_shift.py"
python -B "$D/gridley.py" final-live/sf-bay-delta > gridley-check.json
python -B "$D/banks.py" final-live/sf-bay-delta tiles/sf-bay-delta.pmtiles display-check.json
python -B "$D/sections.py" final-live/sf-bay-delta
python -B "$D/browser.py" final-live tiles/sf-bay-delta.pmtiles watershed-renders
python -I -B model/tools/lab_notebook.py --check
(cd model/ui && npm run check && npm test && npm run build -- --outDir ../../watershed-renders/app)
```

The first three commands need the repository snapshots named by `receipts.json` and `scorecard_20261225/thirtyfirst/inventory.json`. The archive directory contains a folder for each region with its cycle index and unmodified reach geometry files. The regional tiles and the full December 25 archive are external inputs. Their Bay–Delta digests are recorded in `water-inputs.json`. For the intermediate strict test use the attached `strict.map.ts.txt` in place of `ui/src/ui/map.ts` in a scratch tree. No issued files, private observations, user paths or secrets are required to read the saved tables. The complete operational ledgers and original issue-time Feather input trajectories were unavailable here.

Run pytest on `test_sea.py`, `test_cycle.py`, `test_sea_refresh.py`, `test_tidal_scores.py`, `test_tidal_history.py`, `test_display_water.py`, `test_bay_banks.py`, `test_gridley_check.py`, `test_ledger.py`, `test_regions.py` and `test_lab_notebook.py` in `model/python/tests`. The Windows cycle tests used `windows_tests.py` as the pytest entry point to substitute temporary directory junctions where symbolic links are unavailable. Production uses its normal file operations.

Further physical validation needs new measurements, especially at marsh channels and the Feather input boundary.
