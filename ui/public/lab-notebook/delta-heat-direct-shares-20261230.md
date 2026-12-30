# Does changing the fraction from each river improve a full temperature replay?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/delta-heat-direct-shares-20261230.html) · Bay-Delta water pathways · 2026-12-30 · completed

Changing each river's share of incoming water helped Rio Vista. The benefit survived full transport and comparison with an updated starting estimate. All five other station averages worsened slightly.

## Question

Is the apparent gain from changing discharge shares still present after exact routing, beyond updating the starting temperature alone?

## Method

Rebuild the previous forecast from temperatures and flows measured through each issue. Keep the current thermal difference between the three rivers and vary their shares with the water expected to arrive. As a control update the starting temperature alone. Reproduce both earlier input sequences before using them.

Run both cases through the full solver for each start with unchanged earlier temperatures, frozen water flows and archived weather. Compare simulated channel temperatures directly and add each change to the combined station estimate over a 25-hour handoff.

## Measured

Use the same 50,345 matched observations over six stations. Compare seven starts, periods up to 332 or 334 hours, 24-hour changes and the earlier safeguards. Require five wins and lower average error after omitting each start against the direct starting-temperature control. Keep the original Freeport input checks.

## Results

Changing the mix reduced full solver error from 0.8156 to 0.8145°C. The combined station estimate improved from 0.5418 to 0.5407°C. Both improved on six starts and beat their starting-temperature controls on five starts. The advantage against those controls survived omission of every individual date.

At Rio Vista the combined error fell from 0.471 to 0.461°C. The other five sites got slightly worse. The largest relative increase was 0.33 percent. Error in 24-hour temperature changes went from 0.25123 to 0.25115°C.

The full station estimate improved on holding the latest measurement on only four of seven starts. The earlier Freeport forecast also failed its input tests. The previous pulse approximation differed from this full response by at most 0.0104°C root mean square.

## Physics

Changing discharge fractions can alter the heat reaching Rio Vista even without extending upstream temperature trends. This was not enough to improve the other branches.

## Prediction

The additional signal improved the matched starting-temperature control on most dates but failed upstream, station coverage and persistence requirements.

## Decision

Keep the current solver. Check the other freshwater inputs and their mixing shares before applying a change across the region.

## Limitations

Earlier gauge timestamps met the cutoff, but verified on-time retrieval was missing. These seven historical starts motivated the test and cannot validate it independently. The experiment does not establish that the small average difference exceeds measurement uncertainty.

The running record named the correct comparison before simulation. The initial linked file mistakenly contained the previous transport protocol. Its intended text was restored before examining scores.

## Reproduction

Run review_origins.py in the evidence folder to check scores and controls without private measurements. README.md describes how to rerun the measurements with the original private archives.

## Record history

- 2026-12-30 · Registered the direct discharge-only and anchor replays before their full transport comparison.
- 2026-12-30 · Corrected the two protocol links before reading results. Their initial contents came from the preceding study. The registration note records the timing and the prior texts. Kept the original five-minute interpolation and applied the increments relative to quarter-hour values.
- 2026-12-30 · Fourteen direct forecast replays completed. The gain over the starting-temperature control survived, but the full comparison failed.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/delta-heat-direct-shares-20261230.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/delta-heat-direct-shares-20261230.json)
