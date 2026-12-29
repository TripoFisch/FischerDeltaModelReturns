# Do the six marsh replays already store water in either restoration?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/montezuma-storage-inventory-20261229.html) · Suisun Marsh · 2026-12-29 · completed

Neither restoration is an explicit pool or floodplain in any of the six assembled runs. A separate tract in the eastern Delta is missing from the first five replays.

## Question

Which floodplains, reservoirs and mapped links does the solver actually use on each start?

## Method

Compare source geometry, configured selection and actual pool and ground registration on each frozen date. Check location, outlet and overlap.

## Measured

Named water bodies, mapped connection, activation, ground extents and changes across issues.

## Results

The expanded original solver matched the named reservoirs in each hydraulic archive. Every case had 484 nodes and 553 channels. The first five had nine pools. November 19 had ten. New Hope and West of Snodgrass were the two active flood blocks in every case, both over 27 km from the projects.

The McCormack-Williamson pool appeared in both configuration families. The setting disabled its separate flood block on all dates. Only the November 19 archive actually supplied the pool and its three assigned outlets. This agrees with the independent report from the main research branch.

None of the 13 marsh nodes checked had a reservoir connection or external boundary flow. The only 26 source terms were agricultural diversion and drainage entries. The two named structures here were the main salinity gates and the Roaring River intake. We positioned all compiled reservoir links, including those without a mapped pool polygon. The closest was Tule Red, 8.67 km from Bradmoor and 9.80 km from the Montezuma entrance.

## Physics

The current network has no explicit restoration storage at either location. Existing composite cross sections and drainage assignments might still absorb part of the signal. Their overlap cannot be excluded by names or distance checks alone.

## Prediction

This is a geometry and initialization audit. Pool count differs between the two input families, so each intervention must be compared with the control from its own start.

## Decision

Permit the preregistered isolated storage trials under those limits. Retain the original eastern pool assignments for the current pairs and track the discrepancy separately.

## Limitations

A solver census cannot prove absence of implicit storage in calibrated channel geometry or drainage series.

## Reproduction

Run storage_inventory.py with each of aug19, sep03, oct03, oct18, nov02 and nov19 and then the collect argument. Next run storage_outlets.py. Both use the pressure trial environment and the archived model map. Pool outlines credit OpenStreetMap contributors under ODbL in the receipt.

## Record history

- 2026-12-29 · Registered before inspecting the new numerical results.
- 2026-12-29 · Repaired a variable collision in the map helper and rechecked every date. All compiled reservoir links lie outside the surveyed sites.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/montezuma-storage-inventory-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/montezuma-storage-inventory-20261229.json)
