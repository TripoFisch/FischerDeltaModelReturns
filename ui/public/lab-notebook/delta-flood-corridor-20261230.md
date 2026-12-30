# Can imagery locate the submerged channel near Woodland?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/delta-flood-corridor-20261230.html) · Bay-Delta water pathways · 2026-12-30 · completed

The constrained path repeatedly passed about 49 m west of the gauge. A wider search jumped between distant bodies of water. Neither located the low-flow channel conclusively.

## Question

Do mapped stream lines or a persistent wet corridor from another satellite improve on the gauge as a proxy for the channel location?

## Method

Compare a fixed gauge longitude, mapped flowlines and a path through Landsat 5 wet frequency. Assess narrow-strip wet fractions, shifts and alternative definitions on Landsat 7, with the target winter excluded from learning.

## Measured

Check station crossing offsets, held-image agreement, coverage and 100 to 300 m shifts on lower-flow and broader scenes. Treat wetness as distinct from current.

## Results

Fourteen Landsat 5 and eight Landsat 7 passes met the scene visibility screen. For both target winters the locally constrained path crossed 48.7 m west of the station. Without that constraint it crossed 1,121 m east and 679 m west in the two winters.

Across the wider window and two lower-flow test scenes, 62.8% of matched pixels on the learned strip were wet versus 26.2% at the gauge and 54.1% for a 300 m westward shift. The physical flowline proxy had three lateral jumps and two rows without a mapped line.

Within 150 m north and south of the station, neither low-flow scene had enough common visibility across every comparator. The registered near-station test was inconclusive.

## Physics

Water that persists across winters may follow a channel or occupy a stationary pond. Wet fractions on these narrow strips cannot establish current direction or bed location.

## Prediction

Development diagnostic with observed hydraulic inputs. No forecast, independent production benchmark or competitor was scored.

## Decision

Reject a fixed channel relocation. Check the candidate by reversing the training and testing instruments and retain the visibility failure.

## Limitations

The main lower-flow comparison uses two 2006 passes. Growth and drainage since mapping, cloud masks, scan gaps and 30 m pixels can affect the preferred location.

Map strips follow the closest rasterized line per row, so a jump can put two rows on different waterways.

## Reproduction

Use the offline steps in tools/validation/delta_flood_thresholds_20261230/README.md. The replay requires the previously checked Woodland imagery, terrain, mapping and daily discharge caches. Seven numerical reports were reproduced byte for byte.

## Record history

- 2026-12-30 · Registered before tracing or testing a new path. The prior area-only cut could not resolve a 100 m shift.
- 2026-12-30 · Completed the registered comparison and repeated the offline checks. All seven result files reproduced. No operational configuration or issued forecast changed.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/delta-flood-corridor-20261230.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/delta-flood-corridor-20261230.json)
