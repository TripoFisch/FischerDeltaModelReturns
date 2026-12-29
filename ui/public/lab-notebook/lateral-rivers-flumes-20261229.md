# Does a distributed shear law solve the asymmetric floodplain problem?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/lateral-rivers-flumes-20261229.html) · Cross-section flow · 2026-12-29 · completed

Shear resolved across the section helped the asymmetric flume but lost across the other comparison geometries.

## Question

The previous lumped friction calculation was often helpful, but A6 and steep rough beds remained difficult. Can explicitly lateral momentum recover the same observations?

## Method

Return to the original development flumes at Wallingford, Myers and Newcastle with known geometry. Use the original two-zone exchange and divided Manning control and transfer their respective training coefficients from Wallingford A2, A4 and A7. For new strip methods fit only one global main n and one floodplain-to-main roughness ratio on those same training sections, constrained to the previous positive plausible range. Keep 0.16 as the primary transfer and report the fixed sensitivities. Compare high-resistance, asymmetric and steep experiments independently on supplied measured stage. Report Froude regimes. Retain previous omitted flumes separately.

## Measured

Require lower equal-site root mean square log error and median absolute percentage error on matched supplied stages than both the divided and two-zone controls. For bridge to Sturgeon require lower area and stage errors at measured flows than the current fitted section wherever supported, no series with more than 5 percent relative increase in primary error and no unresolved energy, convergence or continuum issue. Keep controls, negative outcomes and unsupported cases visible. No production change.

## Results

At Wallingford A6 the velocity-gradient log error was 0.0386 against 0.0496 for two zones with exchange. Across all seven comparison sections and 138 measurements it was 0.050 against 0.041. Dividing the section with no exchange gave 0.079.

At the two Myers flumes the same comparison was 0.081 against 0.077. At the six Newcastle flumes the error rose to 0.530 against 0.439. The steep gravel N6 case alone gave 0.258 against 0.239.

## Physics

Asymmetric interaction is a plausible use for a distributed calculation. Roughness and wall treatment still limit transfer from the three training flumes.

## Prediction

The specific asymmetric benefit did not establish a robust gain in a second laboratory.

## Decision

Keep A6 as a mechanism check. Do not replace the original two-zone closure or a field section fit with this universal strip law.

## Limitations

Retrospective field and laboratory hydraulics from Wark's 1993 public Glasgow thesis. Only source metadata and a few example measurement fragments were inspected before registration. The earlier Wallingford, Myers and Newcastle laboratory trials are development evidence. Their published measurements are reused openly as such. British field rating curves are a separate cross-site transfer test without chronological claims. The author's roughness choices and stage-discharge values can be dependent. No 2025 or protected Bay periods, production edits or new observations of live rivers.

Isolated hydraulic research with measured boundary data. No forecast skill or production change follows.

## Reproduction

Use an isolated workspace and restore the separately archived published thesis and source receipt. Follow the offline instructions, then run python -B verify_lateral.py all with the separate acquisition cache. Without that cache the source links, results and original public-file checksums remain available.

## Record history

- 2026-12-29 · Registered the comparison before evaluation.
- 2026-12-29 · Completed the registered checks and saved the comparisons and research decision. No operational change.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/lateral-rivers-flumes-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/lateral-rivers-flumes-20261229.json)
