# What does the measured cross section add beyond Sturgeon's fitted area law?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/lateral-rivers-control-20261229.html) · Cross-section flow · 2026-12-29 · completed

The simpler measured profile with a local flow correction gave the smallest matched field water-level error.

## Question

Sturgeon currently infers area and width from repeated surveys. Can a measured profile improve prediction of the amount of water stored at larger observed flows?

## Method

Convert the lower two-thirds by unique stage into historical training sections using each measured flow and surveyed area and width. Require at least eight eligible prior readings. Use channel.fit directly, with the earlier research guard only as a separate diagnostic. Predict area and width at the test discharges. Invert the same surveyed area relation to estimate stage. Compare the prescribed divided, exchange and 0.16 velocity models using independent forward rating curves sampled without held water levels. Flag extrapolations, ambiguous roots, outside-survey levels and bench discontinuities. Compare only common rows.

## Measured

Require lower equal-site root mean square log error and median absolute percentage error on matched supplied stages than both the divided and two-zone controls. For bridge to Sturgeon require lower area and stage errors at measured flows than the current fitted section wherever supported, no series with more than 5 percent relative increase in primary error and no unresolved energy, convergence or continuum issue. Keep controls, negative outcomes and unsupported cases visible. No production change.

## Results

At 32 high-stage observations across five supported field sections, Sturgeon's current fit gave 19.39 centimetres RMSE. Locally adjusted divided flow gave 16.65, exchange gave 17.56 and the 0.16 strip model gave 18.19. Area log errors were 0.0852, 0.0705, 0.0714 and 0.0740 respectively.

Without local adjustment, the velocity model missed by 71.33 centimetres. With adjustment the Trent still worsened from 22.19 to 24.21 centimetres. Three sites lacked eight training readings. Four additional high-flow cases were outside common inversion support.

## Physics

Observed profiles and local calibration contain information missing from the ordinary fitted area law. They do not justify drawing an unsurveyed bank from sparse measurements.

## Prediction

The field averages improved, yet individual errors and missing inverse support violate the promotion gate. The uncorrected Newcastle velocity model also performed poorly on matched high-flow observations.

## Decision

Prioritize independently surveyed profiles and measured resistance checks. Keep the current production section unchanged.

## Limitations

Retrospective field and laboratory hydraulics from Wark's 1993 public Glasgow thesis. Only source metadata and a few example measurement fragments were inspected before registration. The earlier Wallingford, Myers and Newcastle laboratory trials are development evidence. Their published measurements are reused openly as such. British field rating curves are a separate cross-site transfer test without chronological claims. The author's roughness choices and stage-discharge values can be dependent. No 2025 or protected Bay periods, production edits or new observations of live rivers.

Isolated hydraulic research with measured boundary data. No forecast skill or production change follows.

## Reproduction

Use an isolated workspace and restore the separately archived published thesis and source receipt. Follow the offline instructions, then run python -B verify_lateral.py all with the separate acquisition cache. Without that cache the source links, results and original public-file checksums remain available.

## Record history

- 2026-12-29 · Registered the comparison before evaluation.
- 2026-12-29 · Completed the registered checks and saved the comparisons and research decision. No operational change.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/lateral-rivers-control-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/lateral-rivers-control-20261229.json)
