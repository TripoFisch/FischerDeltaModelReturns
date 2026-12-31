# Do flood tides bring turbid water up Miner Slough?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/prospect-optics-20261231.html) · Whole-system quality assessment · 2026-12-31 · completed

Lower Miner carried a large returning current in the later records. Storage recovered much of it. The measured water was not consistently more turbid on the rising flow.

## Question

Do the measured upstream returns and available turbidity support a proposed mechanism linking the slough to the restored wetland?

## Method

Keep the original paired discharge, velocity and model clocks and require matching directional evidence. Compute a returning-volume index by summing sampled upstream discharge times 900 seconds on matching quarters. Count strong false returns, missed returns and weak predictions separately.

Check a published single-breach hypothesis using CDEC turbidity and conductance in the same six windows. Require at least 90 good quarter hours per 25-hour block and at least 12 strong samples in both directions. Inspect adjacent Ryer water at the same times. Never convert the optical index to mass.

## Measured

Sampled negative-flow volume, directional conflicts, missing coverage and 25-hour within-station flood minus ebb differences in FNU and µS/cm.

## Results

Over 5,244 later paired observations the measured negative-flow index was 238.56 million m³. Untreated Sturgeon and DSM2 gave only 67.71 and 67.72. The earlier coupled basins gave 251.96 and mapped storage 294.28. The mapped case recovered reversals but moved too much water over the four periods combined.

Among 2,125 strong measured upstream samples there were 514 opposite strong predictions in the original model and 513 in DSM2. The mapped test left 11 and produced 55 strong false returns. It also had 27 weak modeled currents among all 5,044 confirmed strong samples.

The mapped test created a false return of 49.11 million m³ in August when no negative quarters were measured. In the final start the measured index was 52.31, the original model 2.10 and the mapped calculation 51.12. Dates matter.

Of 43 later blocks, only 13 had higher median Miner turbidity on flood. The median contrast was −0.08 FNU. On simultaneous Ryer support, 14 blocks were positive and the median was −0.095 FNU. Conductance was higher in 31 of 43 local blocks, by a median of just 1 µS/cm.

No early 25-hour block passed both directional and coverage screens. A change in the chemistry contrast over time cannot be inferred. The checked Sutter instrument lists also lacked 2026 water chemistry.

## Physics

The observations support strong reversed flow. They do not show a steady increase in local turbidity with that reversal. Settling, different source waters, changing vegetation and sensor effects remain possible.

## Prediction

The earlier simulation in the literature described a different design. These readings test a mechanism and cannot rank that published model against Sturgeon.

## Decision

Retain the directional and optical checks separately. Do not assign sediment or salt transport from the sign of discharge alone.

## Limitations

Missing and flagged readings stay out of the contrast. Only inner dates were used for the added water-quality calls. Water quality can be provisional. A small difference may be comparable to instrument precision or a local sensor effect. Velocity and discharge can share a rating calculation.

The return index is sampled at a single site. It can count the same water repeatedly and is neither a marker trajectory nor a net transport volume. Trial geometries remained unverified and no prediction was changed.

## Reproduction

Use the studies listed in plan.md and the previous private station snapshots. Run get_optics.py PRIVATE/optics-src, then test_optics.py and optics.py PRIVATE LAB SOLVER_SCORES SPUR_SCORES OUT using the dated study directories on PYTHONPATH. Match the supplied response hashes. Run verify_optics.py for the stored summaries.

## Record history

- 2026-12-31 · Registered the protocol before opening new results.
- 2026-12-31 · Retain the directional and optical checks separately. Do not assign sediment or salt transport from the sign of discharge alone.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/prospect-optics-20261231.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/prospect-optics-20261231.json)
