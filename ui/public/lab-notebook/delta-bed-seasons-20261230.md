# Does storing heat in the bed help in other seasons?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/delta-bed-seasons-20261230.html) · Bay-Delta water pathways · 2026-12-30 · completed

The bed calculation improved a seventh September replay at three conductivities. The available hydraulic history starts too late to check a different season.

## Question

Is the small gain consistent across different thermal regimes, bed conductivities and other start dates?

## Method

Check earlier months using the same stations and clocks. Compare each at both ends of the sand conductivity range.

## Measured

Require complete upstream inputs, supported weather, paired thermometer errors and energy closure.

## Results

The frozen November archive begins on July 22 at 08 UTC. Every registered monthly start from December 15, 2025 through July 15, 2026 lacks the earlier hydraulic warm-up. A second available hydraulic bundle starts even later, on August 3.

September 18 provided 7,994 matched temperatures over 14 days. Mean station root mean square error was 0.921 °C with no riverbed and 0.905 °C with the five layers. Using the lower and upper conductivities gave 0.908 and 0.903 °C respectively. Holding the most recent water temperature scored 0.425 °C.

## Physics

The small reduction persisted at both ends of the tested sand conductivity range. Changes in seasonal heat storage remain untested.

## Prediction

September adds another development case. None of the eight prespecified seasonal checks had the necessary water forcing. A held reading still wins in this window.

## Decision

Keep bed conduction in the lab. Seek hydraulically consistent earlier archives before judging a seasonal change.

## Limitations

No frozen control exists in this bundle for the winter or spring comparisons. Earlier measurements alone cannot reconstruct river operations. The September hydraulic inputs can contain later information.

## Reproduction

Use the private paths in delta_quality_paths_20261230/replay.md and put that study and delta_heat_mud_20261230 on PYTHONPATH. In an empty season/09-18 folder, create network.pickle by passing season.py the frozen package and the absolute cache filename. Redirect standard output to water.log there. Run bounds.py with arguments 09-18, the parent season folder, the reference database, and a private output directory. Confirm the seven-day warm-up, source digest and per-case budgets.

## Record history

- 2026-12-30 · Registered before evaluation.
- 2026-12-30 · Keep bed conduction in the lab. Seek hydraulically consistent earlier archives before judging a seasonal change.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/delta-bed-seasons-20261230.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/delta-bed-seasons-20261230.json)
