# Can the existing channel volume supply both Chadbourne paths?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/montezuma-chadbourne-section-20261229.html) · Suisun Marsh · 2026-12-29 · completed

The archived section already contains enough width for both visible arms. At the middle test level, allocating about 37% to the southern path preserves total water and gives a small frictional difference.

## Question

Do the hydraulic sections and surveyed widths support a mass-conserving parallel route with different resistance?

## Method

Check both archived static section sets. Partition the existing section at every elevation. Compare an exact split control, shorter frictional length, additional banks and curved routes.

## Measured

Top width, area and volume closure, frictional length, equivalent conveyance, geometry sensitivity and unresolved junction details.

## Results

Both geometries have the same 114 section rows and a single 1,303.02 m interval between nodes 390 and 388. The identified division and rejoin are approximately 267 and 959 m into that interval. No new junction stage or internal gauge is available. Existing withdrawal and return terms are attached to the nodes.

At +1 m the existing midpoint is 33.56 m wide against 29.57 m for the combined photo-based arms. Across +0.5 to +1.5 m the midpoint exceeds the paired estimates by 8.5%, 13.5% and 21.4%. The southern share ranges from 33.5% to 38.3%.

With the central width split the combined static widths, areas and volumes agree with the original within 3 × 10⁻¹⁶ relative to the maxima. The symmetric split reproduces the original conveyance. Accounting for the 58.24 m shorter branch increases total steady midpoint conveyance by 0.85%.

The additional-bank alternative reduces conveyance by 5.71% at +1 m, but its banks may already be counted. The curvature alternative reduces it by 6.74%, but the southern proxy varies by 32.6% across response lengths. Neither clears the geometry conditions.

## Physics

Two end points and one midpoint support an equivalent parallel path, with both arms sharing the original hydraulic length and the shorter path reducing frictional distance only. This cannot reproduce actual junction pressure or transit times.

## Prediction

No dynamic forecast, stage fit or salinity score was used. The closure check concerns stationary cross sections.

## Decision

Advance only the symmetric control and the shorter frictional route, including the prior width brackets. Keep the bank and curve costs out of the replay. Require a dynamic control for mass, geometry and numerical equivalence before judging station results.

## Limitations

The photographs do not establish the submerged depths. Equal hydraulic lengths conserve volume and do not shorten wave travel time.

## Reproduction

Run python -Bu chadbourne_section.py with the two frozen static geometry files and signed survey evidence in the research environment. Compare the three section positions before considering any modeled response.

## Record history

- 2026-12-29 · Registered before inspecting the new numerical results.
- 2026-12-29 · All static width, area and volume checks passed. Retain the symmetric control and shorter friction length only.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/montezuma-chadbourne-section-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/montezuma-chadbourne-section-20261229.json)
