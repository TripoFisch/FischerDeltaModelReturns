# Does signed turning predict measured velocities at new stations?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/turn-transfer-velocity-20261229.html) · Bay-Delta water pathways · 2026-12-29 · completed

The turning estimate improved nine of ten previously unused instruments. It lost 5.23% at Cape Henlopen and missed the final-day target outside the Bay.

## Question

All 20 earlier development records improved with a signed area term. Is that a feature of those surveys?

## Method

Primary candidate is the frozen single signed-area correction labeled spin. Compare with both independent along and cross coordinates using the previous shared slack model (joint), its unweighted pair, the original seven constituent forecast and holding. Report separately the existing acceleration, two-term acceleration and separate-band variants. Reuse exactly the two prior tide designs without fitting any shared coefficients on these sites.

## Measured

Primary support uses both layers, the previously used flood axis and all but the uppermost bin. Require dates inside the recorded deployment, at least 80% of paired six-minute slots in each of two earlier fortnights and the target and complete window bounds as in the prior six surveys. No interpolation through gaps. No site replacements for poor coverage. Report all failures and include comparison with a held profile only where the last pair is valid. Require lower mean along-axis and full-vector errors in both Bay and external cohorts, no regional mean regression by archive prefix, no site more than 5% worse, lower errors at a majority of sites, no worse last day or first five days in each cohort. Also show the score giving each other region equal weight. This gate is for velocity alone. No operational promotion.

## Results

The 14-day Bay error was 73.94 cm/s for holding the last reading, 12.37 for the seven tidal periods, 8.75 for the earlier slack calculation and 8.55 with turning. The full horizontal vector error fell from 10.16 to 9.95 cm/s. The first five days improved from 8.58 to 8.24 cm/s.

At six other sites the same four 14-day errors were 66.42, 11.28, 9.56 and 9.35 cm/s. Each of the three external regions has two instruments, so weighting these regions equally gives the same result. Full vector error fell from 11.53 to 11.23 cm/s but final-day axial error rose from 10.37 to 10.55 cm/s.

Cape Henlopen worsened from 9.75 to 10.26 cm/s. Delaware’s average rose from 9.98 to 10.01. The separate daily and twice-daily interaction reduced the largest loss to 1.85%, with mean errors of 8.41 cm/s in the Bay and 9.41 elsewhere. It was a secondary comparison.

The seal was copied outside the compute guest at 18:37:09 UTC before the first target receipt at 18:37:18 UTC. All 13,434 Bay and 20,159 non-Bay paired times used the precomputed forecasts. No target adjustments were made.

## Physics

Modeling rotation appears useful at many instruments, even at the Bay Bridge sites. A single rotating term does not respond equally well at every entrance.

## Prediction

The primary hypothesis failed the individual loss, regional and final-day safeguards. Historical forecast error was lower than holding at all ten sites. There was no comparable two-layer DSM2 product.

## Decision

Keep this sealed result as the independent test for these methods. Reopen the dates only for labeled development and examine why the smaller interaction model is less sensitive.

## Limitations

Use only raw weekly records for 28 historical days before each launch, the deployment metadata and tide times computed from the clock. Predict every minute in the next 14 days and save the predictions and their digests before requesting any target week. No later reading enters a fit. This is a replay with a historical instrument survey, not a contemporary issued forecast. There is no comparable DSM2 profile or USGS transverse channel here. Do not use previously opened profile sites or the reserved UWA or USGS periods.

## Reproduction

Use the study guide and pinned inputs. Preserve the case clocks, station exclusions and earlier controls. Recreate intermediate arrays in separate private scratch.

## Record history

- 2026-12-29 · Registered the method and acceptance tests before looking at its results.
- 2026-12-29 · Recorded the results and the decision. No deployed settings changed.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/turn-transfer-velocity-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/turn-transfer-velocity-20261229.json)
