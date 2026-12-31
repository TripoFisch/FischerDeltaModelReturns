# Does the last six hours of salt usually carry into tomorrow?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/delta-salt-carry-20261231.html) · Forecast verification · 2026-12-31 · completed

Learning how much a recent salt shift usually lasts improved the day-one median at all five settings. Freeport still lost ground, even where Mossdale improved. None of the five settings passed the full comparison.

## Question

Can an instrument’s own earlier record distinguish a continuing shift from a transient one before we update its forecast?

## Method

Keep the unchanged forecasts, previous adjustment file, station identifiers and coverage from delta-salt-edge-20261231. Use only the short changes from the preceding experiment. Work on the same hourly series after fitting the tide to the pre-issue history. In that earlier history, sample one transition every 25 hours. Compare the next 25-hour median with the previous 25-hour median. Require at least 20 hourly bins in each, as well as the previous short-block support, and at least twelve transitions. Never read across the forecast origin.

At each station use two explanations separately. One is the recent six-hour shift. The other is half the change relative to the same phase 25 hours before. For each, fit the proportion of the change retained at the next tide by a no-intercept regression clipped to zero through one. Require lower squared error than zero change in both chronological halves using the smallest fitted proportion. Separately use the clipped median of the individual ratios under the same squared-error guard. Compare all four methods. Add a fifth using just the smaller same-sign adjustment supported by both regression estimates. Unsupported cases keep the previous forecast. Preserve the original decay and day fourteen. Freeze all estimates before opening future observations.

Apply the same station and forecast windows and criteria as the preceding trial. Require both upstream sites to improve and more than half the conductivity stations to improve with a lower median on day one and both later groups. Require no median harm on day two and over the fortnight. Ties do not count as wins. Show changed counts and compare both marsh stations separately.

## Measured

Historical transitions and response estimates, station error, changed predictions, wins and ties against the controls and original turnover estimate.

## Results

Verified the old estimates at all 875 station starts. The fitted response to the recent change was positive at 591 starts under least squares and 359 under median ratios. The previous-phase comparison gave 633 and 491 positive responses.

The median ratio using the earlier tidal phase reduced typical day-one conductivity error from 21.712 to 20.682 µS/cm. It improved 15 of 23 gauges. The fortnight median fell from 33.793 to 33.525. Day fourteen stayed exactly the same.

On the latest one-day group, requiring both signals to agree improved 15 stations but lowered the median by just 0.002 µS/cm. The recent median method lowered error at Mossdale by 12.740 and raised it at Freeport by 0.031. A small loss still counts under the stated rule.

The median phase rule improved both salinity stations in the newest group but only one over the original two weeks. No method passed the combined conductivity test in any of the three short windows.

## Physics

A pulse can continue or reverse on the next tide. A station history can help estimate which is common. It still cannot show how a particular new pulse will reach a different branch.

## Prediction

Require improvements at both upstream sites and most stations on day one and both later windows, with no median harm on day two or over the full period.

## Decision

Do not change the operating forecast. The change at one river entrance does not transfer reliably to the other. Test measured travel times and the source of the new water independently of these fitted gains.

## Limitations

This is a repeated historical screen. The fit removes tides with all pre-issue data, so the transition fits are training diagnostics. They are not withheld forecasts. Adjacent training steps share one block and a station can change within a storm.

## Reproduction

Keep the earlier forecasts and station snapshots fixed. Rebuild each adjustment, check its digest and run the existing scorer as documented in README.md.

## Record history

- 2026-12-31 · Recorded the comparison, prior inputs and decision criteria before evaluating outcomes.
- 2026-12-31 · Do not change the operating forecast. The change at one river entrance does not transfer reliably to the other. Test measured travel times and the source of the new water independently of these fitted gains.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/delta-salt-carry-20261231.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/delta-salt-carry-20261231.json)
