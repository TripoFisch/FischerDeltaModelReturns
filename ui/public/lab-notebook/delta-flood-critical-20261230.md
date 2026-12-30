# Does the field evidence support critical flow over a road?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/delta-flood-critical-20261230.html) · Bay-Delta water pathways · 2026-12-30 · completed

Both measured paths were below the critical speed in all seven surveys under a section-average calculation. A literal free overflow overpredicted discharge.

## Question

Can the paired widths, areas and measured velocities distinguish an ideal free overflow from submerged or subcritical flow?

## Method

Compute rectangular hydraulic depth, section Froude number, minimum specific energy, measured energy and the energy available from the previously inferred opening. Repeat by season, location, rating and velocity-head uncertainty.

## Measured

Report both branches, errors under a literal free-control assumption and branches that cannot meet the minimum head.

## Results

Main-channel Froude numbers ranged from 0.21 to 0.27 and overflow from 0.10 to 0.71. Even with 10% more flow and 10% less area the maxima were 0.35 and 0.92.

The local gauge increment exceeded the ideal minimum energy in six of seven cases. With the measured width and that increment taken as available head, the ideal free-flow estimate missed by 1,268 m³/s on average, with a positive bias of 1,260 m³/s.

Adding the full main-channel speed head raised the average error to 1,757 m³/s. Reducing available head by 10 cm left 982 m³/s error. Even the three Good or Fair reports had 758 m³/s mean error under the initial assumption.

## Physics

An average Froude number below one indicates subcritical flow under the assumed rectangular equivalent. A speed head cannot be added to a local water level without knowing the actual control and energy losses.

## Prediction

Development diagnostic with observed hydraulic inputs. No forecast, independent production benchmark or competitor was scored.

## Decision

Reject literal free overflow at the measured widths. Keep submergence, locally uneven flow and differing survey positions open as explanations.

## Limitations

These are local survey sections. A different unsurveyed section can be critical. The opening came from a model fitted without the target season, not from a surveyed crest.

The sensitivity range is illustrative. Equivalent depth does not resolve a jet over part of an irregular cross section.

## Reproduction

Use the offline steps in tools/validation/delta_flood_transects_20261230/README.md. The replay requires the previously checked Woodland field, terrain and map caches. Eight numerical reports were reproduced byte for byte.

## Record history

- 2026-12-30 · Registered before calculating criticality or energy support. The separate station rating remains a control.
- 2026-12-30 · Completed the registered comparison and repeated the offline checks. All eight result files reproduced. No operational configuration or issued forecast changed.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/delta-flood-critical-20261230.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/delta-flood-critical-20261230.json)
