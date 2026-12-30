# Can a partially visible bank be distinguished from the moving water?

Registered 2026-12-30T17:12:43.778725+00:00 on the 2.1.5 research tree.

Does a spatially trained visible-water threshold improve the previous shoreline while preserving support for high flows?

Fit only on the supplied earlier Sentinel-2 near-infrared labels, withholding each earlier winter in turn. Keep each later image unopened. Use the unchanged reach control, earlier connected shoreline, mapped polygon and refitted width law as independent comparisons. Require at least three local usable training dates. Query the same height and discharge for all candidates.

First choose a monotone stage threshold per cell using the least number of label conflicts. On ties prefer the mapped shelf. Compare a solution supported only where both wet and dry records exist, a minimum cut with a half-mismatch penalty on disagreeing adjacent cells, and a zero-penalty alternative with no spatial links. Revert to the previous contact prediction outside the optically supported area. Constrain a second version of each to four-face access to the mapped canal, allowing surveyed channel cells to supply contact but not to count automatically as visible.

An independent hydraulic alternative retains connected terrain when the reported flow exceeds the earlier descriptive 100 cubic metres per second transition or the observed highest single-channel level. Also compare the earlier conditional contact method when neither support trigger is satisfied. A topology alternative imposes contact using only predicted visibly wet paths. Do not move levees or the station. Check monotonicity for the unconstrained static-stage family and exact local costs.

Evaluate the same spatial regions, errors and controls as before. A transferable physical gate needs lower total errors and higher water overlap than static and connected terrain, no worse than width projection for either class of errors and no worse high-flow error than terrain for the primary and alternate optical rules. A useful diagnostic also beats the earlier contact method in pooled error and overlap, without claiming physical reconnection. Retain failures and test one specified primary and simpler control later even if no rule qualifies.

A regularized classification can cover vegetation or a dark waterway without identifying submerged width. High water and low flow may follow different clocks. The measured stage at the time of an image is not an upstream hydraulic prediction.
