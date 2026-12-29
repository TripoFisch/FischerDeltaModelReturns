# Do the physical closures transfer to the measured British river ratings?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/lateral-rivers-river-20261229.html) · Cross-section flow · 2026-12-29 · completed

The leading lateral velocity model lowered typical percentage error but raised the field log error.

## Question

The field channels have rougher floodplains and local controls. Are natural river measurements consistent with a local uniform flow approximation?

## Method

Reserve the natural river stage comparisons until after freezing the scoring methods. Use fixed Manning n of 0.032 for the main channel and 0.050 for the floodplains, then an earlier-stage scalar correction on the lower two-thirds for each site. Respect the surveyed slopes and roughness limits. Compare the divided and exchange control, velocity gradient, discharge gradient and two fixed eddy sensitivities. Preserve per-site scores and group the two known weir sites separately. With no usable bankfull control, retain the explicit fixed comparison.

## Measured

Require lower equal-site root mean square log error and median absolute percentage error on matched supplied stages than both the divided and two-zone controls. For bridge to Sturgeon require lower area and stage errors at measured flows than the current fitted section wherever supported, no series with more than 5 percent relative increase in primary error and no unresolved energy, convergence or continuum issue. Keep controls, negative outcomes and unsupported cases visible. No production change.

## Results

Across 127 British pairs its site-balanced discharge log error was 0.285, against 0.280 for divided flow and 0.269 for exchange. Median site percentage errors were 11.68, 14.59 and 15.62 percent respectively.

The velocity model's error was 0.492 at two sites near weirs and 0.166 across the other six sections. The higher 0.64 eddy coefficient gave 0.255 overall, but the experiment did not permit changing the primary comparison after seeing these results.

## Physics

Control structures and differing levels of confinement are plausible reasons a stationary local resistance is insufficient. The data do not determine a unique eddy viscosity.

## Prediction

The 0.16 velocity law could not outperform both controls. Inverse comparisons and velocity profiles remain distinct questions.

## Decision

Reject broad transfer. Keep structure-controlled reaches separate when testing any local rating law.

## Limitations

Retrospective field and laboratory hydraulics from Wark's 1993 public Glasgow thesis. Only source metadata and a few example measurement fragments were inspected before registration. The earlier Wallingford, Myers and Newcastle laboratory trials are development evidence. Their published measurements are reused openly as such. British field rating curves are a separate cross-site transfer test without chronological claims. The author's roughness choices and stage-discharge values can be dependent. No 2025 or protected Bay periods, production edits or new observations of live rivers.

Isolated hydraulic research with measured boundary data. No forecast skill or production change follows.

## Reproduction

Use an isolated workspace and restore the separately archived published thesis and source receipt. Follow the offline instructions, then run python -B verify_lateral.py all with the separate acquisition cache. Without that cache the source links, results and original public-file checksums remain available.

## Record history

- 2026-12-29 · Registered the comparison before evaluation.
- 2026-12-29 · Completed the registered checks and saved the comparisons and research decision. No operational change.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/lateral-rivers-river-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/lateral-rivers-river-20261229.json)
