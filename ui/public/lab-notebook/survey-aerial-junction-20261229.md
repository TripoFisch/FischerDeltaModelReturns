# Are the channel entry and handoff distances geometrically consistent?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/survey-aerial-junction-20261229.html) · Field survey mapping · 2026-12-29 · completed

Nine explicit river pairs meet within 134 m. Four show a mapped gap over 100 m.

## Question

A tributary can be routed to the wrong physical bank or several hundred metres short of its mouth. How large are discrepancies where both supplying and receiving reaches have explicit geometry?

## Method

Inspect the released Bay river registry and code for handoff semantics. For each explicit pair compare donor outlet, receiver insertion, continuous projected distance and extent. Keep intentional artificial bridges and unrepresented branches identifiable. Compare any pair within the fixed image cutouts against visible water using all thresholds. Do not infer a connecting channel from distance alone.

## Measured

Retain off-axis, unsupported and intentionally bridged cases with roots in the source. A geometrically close crossing alone does not establish a hydraulic flow path. Flag over 100 and 300 metres. No live rerouting.

## Results

The Merced–San Joaquin gap is 133 m. The Feather, Stanislaus and Tuolumne have gaps of about 118, 120 and 116 m. No gap exceeds 300 m.

The Yuba handoff uses a vertex 50.8 m along the receiver from the nearest point on a segment. Only the Bear and Putah inlets lie downstream of the last receiving gauge among these pairs.

## Physics

The publisher accounts for measured downstream flow above the last gauge. Handoff placement can affect drawing and timing without adding the same tributary flow twice.

## Prediction

The geometry check does not quantify travel time, mass or forecast skill.

## Decision

Test independently constrained connecting paths before changing operational handoffs. Retain intentional bridges.

## Limitations

Sturgeon 2.1.3 internal work at locations implicated in the earlier survey-identity study. Use only public, bounded 2020 and 2022 aerial subsets and the 2017–24 field measures already studied. No reserved dates or 2025 data. No forecast gains or changes to production. An aerial photograph cannot reveal the bed, velocity, flow sign, a crossing beneath a bridge, or a flood pathway's connectivity at another stage. Treat visible water and survey offsets as independent diagnostic evidence. No source imagery in the public repository.

The numerical tests are isolated research only. No production change. These are historical measurements of spatial agreement. Public imagery statistics are derived from USDA NAIP via the California Department of Fish and Wildlife under Creative Commons Attribution.

## Reproduction

Use an isolated workspace and restore the separately archived 2017–24 survey responses and the 2020 and 2022 USDA NAIP subsets. Follow the offline instructions, then run python -B verify_flights.py all with the separate acquisition cache. Without that cache the source links, results and original public-file checksums remain available.

## Record history

- 2026-12-29 · Registered the comparison before evaluation.
- 2026-12-29 · Completed the registered checks and saved the comparisons and research decision. No operational change.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/survey-aerial-junction-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/survey-aerial-junction-20261229.json)
