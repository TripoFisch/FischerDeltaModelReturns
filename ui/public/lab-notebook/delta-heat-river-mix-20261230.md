# Does the changing blend of three rivers alter Freeport temperature?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/delta-heat-river-mix-20261230.html) · Bay-Delta water pathways · 2026-12-30 · completed

Changing the blend of the three rivers every day did not improve the forecast. The more promising result came from letting earlier temperature changes fade once the last measured water had passed.

## Question

Does accounting for the flow on each parcel's departure day improve temperature predictions?

## Method

For the day of water arriving at Freeport and the day arriving at each future lead, pair upstream hourly temperature and positive discharge. Require 18 matched hours. Estimate each river's temperature difference from Freeport, allowing for heat exchange. Compare the mixture arriving now to the future mixture using flow fractions from those departure days.

Test changing fractions alone, a faster transit, and letting the temperature difference fade over one additional travel time after the last observed parcel. Calculate the fading alternative for both changing and fixed shares. Carry the main changing mixture through the full solver. Use shifted pulses only as estimates for alternatives.

## Measured

Reproduce the earlier 6,547 measured positive-flow intervals at Freeport and 50,345 downstream station comparisons. Keep all seven starts. Require gains against the previous branch forecast and the original temperature controls, as well as passing the earlier downstream tests.

## Results

Daily mixtures gave 0.937°C error at Freeport compared with 0.929°C for fixed weekly fractions and 0.862°C for holding. Faster travel gave 0.805°C but beat the existing constant on only four starts. Changing fractions alone gave 0.919°C.

Fading the change gave 0.8594°C with daily fractions or 0.8587°C with fixed fractions. Both beat the existing constant on all seven dates, but beat holding on just four. Dropping a date could reverse the advantage.

The full Delta forecast worsened from 0.8156 to 0.8333°C. The exact station correction worsened 0.5418 to 0.5603°C. No station improved on average in the solver. Error in the daily change rose from 0.2512 to 0.2526°C for the corrected stations.

The approximate station estimate with changing fractions alone beat the previous combined estimate on six starts, averaging 0.5405°C instead of 0.5418°C. This difference is too small to rely on. For the main mixture, the approximate change at Rio Vista differed from the full rerun by up to 0.173°C.

## Physics

The day of departure matters for heat transport. Earlier anomalies need not persist indefinitely once the last observed parcel has passed.

## Prediction

The full changing mixture and all alternatives missed at least one safeguard. Fading limited an important error without consistently beating the latest observation.

## Decision

Keep the current model. Check flow fractions alone by direct transport and estimate how long a measured upstream change persists from independent release records.

## Limitations

This follow-up reused the original seven starts after the first comparison. The gauge data were retrieved after issue. No independently issued forecast or unseen season was available.

Flow shares neglect later diversions, exchange with storage and remaining tributaries. Faster estimates and fading changes have not been verified through direct transport.

## Reproduction

Run review_upstream.py in the evidence folder to check scores and controls without private measurements. README.md describes how to rerun the measurements with the original private archives.

## Record history

- 2026-12-30 · Registered changing shares and travel memory after seeing the first source scores and before inspecting these new estimates.
- 2026-12-30 · All seven full mixture replays completed. Recorded the benefit from finite memory and the failed persistence tests.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/delta-heat-river-mix-20261230.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/delta-heat-river-mix-20261230.json)
