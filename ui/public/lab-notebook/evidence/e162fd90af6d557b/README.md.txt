# Did a salt correction based on travel time work on other dates?

**The regional gain did not hold up.** The earlier correction let the starting difference in salt level fade with a five-day time constant. The challenger used local channel depth, the direction of the salt gradient and the tidal response at each gauge. It helped in 75 of 109 station periods, tied once and hurt 33 times. The larger losses outweighed the more frequent small gains. We are keeping the original model unchanged.

We measured specific conductance, a salt indicator. All errors below are in µS/cm. At each station and start we took the square root of the average squared difference from observed values, then averaged those errors with equal weight. A low number means closer to the readings. A large miss at a salty station counts in absolute units. It can dominate even if most changes at fresher stations are favorable.

## The test on three other starts

| Historical start in 2026 | Supported sites | Readings | Uncorrected | Five-day fade | Fade plus tidal adjustment | Full travel rule | Hold last reading |
|---|---:|---:|---:|---:|---:|---:|---:|
| August 19 | 42 | 56,231 | 347.16 | 294.14 | 276.42 | 288.13 | 386.96 |
| September 3 | 42 | 56,243 | 423.55 | 362.13 | 342.61 | 360.72 | 574.14 |
| November 19 | 25 | 19,547 | 655.79 | 660.94 | 667.87 | 696.22 | 813.38 |
| Combined | 109 cases | 132,021 | 447.38 | 404.47 | 391.71 | 409.70 | 556.89 |

The [test plan](depth-test-transfer-plan.md) fixed the full travel rule as the main test. We also recorded the components before scoring. The adjustment to the tides alone had a lower error overall but still lost in November. Picking the best component after this test would require another evaluation on unseen dates.

The 43 station positions provided 129 possible cases. A case needs 24 observed quarter hours within the band of interest. One site had insufficient support in August and September and 18 in November. All 109 qualifying cases also had a launch hold. The full travel rule beat that hold **49 times**, compared with 43 for the five-day fade. Of the differences from the five-day fade, 41 improved by over 5% and 19 worsened by over 5%. The mean signed difference from measurements rose from +20.36 to +67.94. We leave out no difficult station because of its score.

| Lead or group | Pairs | Five-day fade | Full travel rule |
|---|---:|---:|---:|
| Days 1–5 | 109 | 298.41 | 309.06 |
| Days 8–14 | 109 | 467.08 | 459.15 |
| Day 14 | 96 | 457.24 | 445.58 |
| Full window at the eight flagged stations | 24 | 712.81 | 740.78 |
| Full window at the remaining 35 positions | 85 | 317.41 | 316.22 |
| Earlier seven-site geography | 21 | 728.62 | 768.69 |
| Five better aligned positions | 15 | 598.88 | 616.82 |

The first two tests cover 336 hours, the third covers 332 hours. Day 14 there ends after 20 hours. The [daily results](daybook.json) preserve this distinction. They apply each day's own coverage test. The full-window sample may include a short record, so day 14 and full-window numbers can describe different sites.

### What failed at Port Chicago?

This location is assigned at the salty edge in all three additional windows. At the November start there were 796 measured quarter hours out of 1,328. The raw simulation averaged 428 too low. The older fading correction brought it to 1,153 too high. Keeping more of the offset led to an excess of 2,404 and raised RMS by 836.48 over the fading correction, from 2,542 to 3,379. Correcting only the tide in addition to fading gave 2,662. The extra retention helped in September, when RMS fell from 1,836 to 1,598. This comparison identifies a problematic assumption about how long to keep the initial error. A tidal swing alone cannot establish the future salt supply. Missing measurements and the uncertain model position of the station prevent a stronger claim about the real cause.

The November loss determined the direction of the overall change. Other misses matter, too. On September 3, Roaring River and Antioch each worsened by about 189 against the five-day correction. At Mallard Island the August loss was also 189. See the CHANGE rows in [the audit](checks.txt), which list all losses greater than 5% along with both reference stations. The [full station table](transfer.json) includes the earlier ramp and steady-offset controls, biases over the full window and coverage for all bands.

## Could a forecaster have done this?

The station corrections depend on a simulated trajectory over the whole scoring window. We verified which *gauge* values entered the corrections. We do not have evidence that every hydraulic input was available at the launch clock. These numbers describe **conditional replays**. The station-only control used no simulation. It estimated a repeating tide from the prior week, then applied a bounded offset when the recent residual and its trend at launch agreed. It still used archived measurements, which may have been revised or published late.

| Gauge data end relative to launch | Paired station periods | Gauge tide | Recent hold | Previous 25-hour mean | Tide wins against recent hold |
|---|---:|---:|---:|---:|---:|
| Through launch | 108 | 409.46 | 561.94 | 514.63 | 64 |
| Strictly before launch, 15 minutes earlier | 108 | 409.68 | 540.60 | 514.65 | 62 |
| Six hours earlier | 108 | 413.60 | 592.62 | 516.95 | 62 |
| One day earlier | 108 | 403.51 | 652.50 | 508.53 | 67 |

Cache Slough at Liberty Island lacked an eligible August fit. On the 108 nominal comparisons five-day fading averaged 408.08 and the travel rule 413.36. We changed which reading could be used for each lag, including the held reading. These three dates provide little evidence for deliberately delaying observations. The [cutoff plan](depth-test-cutoff-plan.md), [control receipts](meter.json) and [sensitivity rows](cutoff.json) document the test.

Both the August and September issues were at 08:00 UTC. November 19 was at 12:00 UTC. The development starts were October 3, October 18 and November 2 at 08:00 UTC. Each training extract spans exactly seven days through issue time. The first target is one quarter hour later. Across the six launches there are no shared target timestamps. September 3, October 18 and November 2 each reuse 577 previous target times in their prelaunch history. November 19 reuses 369. These readings were in the past by then, but the dates are statistically related. Earlier studies saw these periods with different methods. This is transfer to other dates for the specific estimator, with no claim of an independent season.

## What about DSM2 and Collinsville?

**No matched DSM2 comparison exists here for the three additional starts.** On the original three development dates the [previous result](../bay_depth_travel_20261229/README.md) reproduced. Over 14 days the frozen estimator averaged 584 against 859 for the historical DSM2 QUAL comparison, winning 21 of 21. The region had 124 supported station periods, 122 with a comparable launch hold. The latter averaged 343 versus 389 for the five-day fade. No actual issued DSM2 forecast is implied.

The seven sites were Bacon Island, Middle River, Prisoners Point, Port Chicago, Collinsville, Antioch and Jersey Point. Port Chicago and Prisoners Point are missing from the stricter five because of location concerns. Emmaton contributes to the eight flagged sites and the overall region, outside the competitor comparison.

We confined four follow-ups to those original dates. The transfer set contains none of these new trials.

1. [Timing and level](depth-test-collinsville-plan.md). The October 18 Collinsville five-day RMS was 1,410 against 1,242 for QUAL on 471 readings. Mean errors across 25-hour blocks contributed 59.3% of squared error. On the smaller sample available for every tested time shift, shifting 15 minutes removed only 3 of 1,433. The first two 25-hour blocks were too fresh by 1,887 and 1,321. The main problem was the starting level and its persistence.
2. [New tide shapes and storage](depth-test-mechanism-plan.md). Adding the product of daily and twice-daily oscillations and the square of the twice-daily oscillation reduced the region's 14-day error from 343 to 335. It barely helped the five-day Collinsville loss. A bank filling and draining at different rates scored 363. Shortening the unsupported offset to one twice-daily tide scored 359.
3. [A shorter adjustment](depth-test-transition-plan.md). Replacing the local offset of −1,513 by a bounded launch estimate of −376 cut the October 18 error to 1,216. The same method hurt October 3 and worsened 40 regional five-day cases by more than 5%.
4. [A reversal in the salt trend](depth-test-turn-plan.md). We changed the initial offset only if the past day's movement opposed the weekly trend and pointed toward a smaller offset. With the extra tide products this won all 21 five-day and all 21 full-window QUAL comparisons. Four regional cases worsened by more than 5% over the full period. Lowering prelaunch conductance by 3% took the October 18 score to 1,245, enough to reverse that win. The 3% change tests sensitivity. We have no site-specific calibration certificate for that scale.

We recommend a separate evaluation of the role of changing salt supply on new dates. The experiments leave the river calculation, tracer mass, forecasts and public score unchanged. The [reproduction guide](reproduce.md) explains the estimator, the clock test, the controls and how to verify the results.
