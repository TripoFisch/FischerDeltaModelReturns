# Can coherent temperature paths predict long warm spells?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/spawn-exposure-uncertainty-20261229.html) · Spawning-season exposure · 2026-12-29 · completed

The empirical day-fourteen intervals missed the 80% goal at all three forecast settings.

## Question

Daily temperature errors are correlated. Are event probabilities more reliable if a whole past error path is retained?

## Method

Use completed 2023 errors only for a 2024 and 2026 replay. Build point-centered 80% intervals and event shares by adding intact 14-day error trajectories to model temperatures. Compare independent lead resampling, intact trajectories, and trajectories matched to current source departure or recent variability. Keep all calibration separate from scoring. Retain complete simultaneous windows only and count independent starts. Compare each gauge, river and campaign where supported, including day fourteen. Exclude calibration windows ending after the evaluation launch.

## Measured

Require improved squared probability error for any three-day warm run and daily crossing, no additional false alarms or misses at one half, lower mean interval score and at least 80% empirical day-14 coverage. Report empty event classes and the number of distinct target days. No promotion from overlapping replays.

## Results

Across 676 final-day cases, intact 2023 errors covered 68.9% for the prior, 58.1% for the release-response estimate and 59.8% for the blend. Conditioning the blend on recent state raised coverage to 68.6% and width from 1.55 to 2.17°C.

Keeping the blend errors together caught 209 of 210 warm runs but produced 39 false alarms. Independent permutations caught 202 with 30 false alarms and a lower squared probability error, 0.032 against 0.036.

## Physics

Only a few nonoverlapping events underlie the prior trajectories. An empirical error library cannot guarantee coverage during a new water regime.

## Prediction

The reported intervals are too narrow or displaced. All alternatives failed the release conditions.

## Decision

Reject these bands as calibrated warnings and test additional independent seasons.

## Limitations

Sturgeon 2.1.3 retrospective research. Daily 08 UTC starts May 26 to June 16 and July 1 to July 17, each covering the next 14 days. Fit 2021 and 2022. Develop on 2023. Use 2024 and 2026 as already studied calendar replays except where a new gauge is locked in advance. No 2025 or protected dates. Gauge labels through cutoff only, regional GEFS cycle initialized 20 hours earlier. Check field timestamps, flags and a one-hour embargo. Received times and revisions remain unknown. No water forecast issued at a matching site and clock has been identified. Ecological screens refer solely to water conditions, without inferring fish presence, survival or biological harm. No production change.

Retrospective analysis. No live forecast, alert, fish indicator or public score changed.

## Reproduction

Restore the earlier receipts and matched archived inputs in an isolated workspace. Follow the offline instructions, then run python -B verify_spawn.py all with the separate acquisition cache. Without that cache the source links, results and original public-file checksums remain available.

## Record history

- 2026-12-29 · Registered the comparison before evaluation.
- 2026-12-29 · Completed the registered checks and saved the comparisons and research decision. No operational change.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/spawn-exposure-uncertainty-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/spawn-exposure-uncertainty-20261229.json)
