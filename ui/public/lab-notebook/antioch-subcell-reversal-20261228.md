# Can a mobile front survive reversal without importing the wrong water?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/antioch-subcell-reversal-20261228.html) · Delta salinity · 2026-12-28 · completed

Clearing the front at a reversal or junction still left large errors elsewhere.

## Question

How much of the failure at Dutch Slough follows from carrying residual parcel structure through slack or the ends of the reach?

## Method

In 51 on the original water, separately homogenize bins when the direction of mean cell flux changes, and enforce a bulk mixed half pair only at terminal junction cells. A third arm transports all four reaches with bounded monotone fronts. No time or gauge weights in any candidate.

## Measured

Apply the original broad checks, require Antioch improvement in both errors and at most the same median RMSE as the relevant flat control. Require no fewer DSM2 wins at five days and full window, and lower mean full-window matched RMSE.

## Results

Resetting on flow reversal and mixing terminal cells each won 17 comparisons. Their largest whole-window site losses were 8.02% and 8.69%.

The bounded four-reach version earned 15 wins and raised mean paired error by 1.97 µS/cm.

## Physics

The error survived both changes to how long the front is retained.

## Prediction

None cleared the broader station screen.

## Decision

Reject the three variants and trace upstream supply.

## Limitations

Sturgeon 2.1.3 d4fb95ab plus the earlier guarded Delta restart (research_start.initialize, notebook manifest 8d4000f2). Use all six previous development starts in 2026, August 19, September 3, October 3 and 18 and November 2 at 08 UTC for 336 hours, November 19 at 12 UTC for 332. Use the same issue cutoff, physical clocks and eight stations excluded from the restart. Historical boundaries can be reconstructed after issue. No new real-time skill claims. Do not open the protected reserve. No production change.

These development windows have been examined before. Sensor locations and provisional readings carry uncertainty. Historical forcing can include reconstructed values. No change was deployed.

## Reproduction

Use reproduce.md and receipts.json for run order and input hashes. See matched.md for station support. Full hydraulic and transport reruns need the original private packages.

## Record history

- 2026-12-28 · Registered before evaluating the new candidate.
- 2026-12-29 · Closed the record after the research guest checks. Reject the three variants and trace upstream supply.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/antioch-subcell-reversal-20261228.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/antioch-subcell-reversal-20261228.json)
