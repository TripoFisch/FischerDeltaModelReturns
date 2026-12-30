# Does tidal timing tell us whether to trust a salt-pulse correction?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/salt-phase-trust-20261230.html) · Whole-system quality assessment · 2026-12-30 · completed

Checking whether previous salt pulses arrived at the modeled time retained a smaller but more consistent gain. Both timing checks based on correlation passed the five-day and full-period safeguards in these replays.

## Question

Does a predictable tide justify changing its amplitude, and does checking that prediction prevent the large losses left by the three-day consensus?

## Method

Use the same six replays and three preceding 25-hour blocks as the distribution experiment. Establish the common shape departure and compare it with the prior results before using steering or weighting. Keep the original uniform level correction. Treat every site identically. Do not use a site or comparator outcome to set any parameter.

First, multiply the common departure by the median of the squared positive correlations between each preceding measured tidal day and the opening hydraulic wave on their paired slots. No delay search. Second, project residuals onto the proposed change in each earlier day and use the least supported fraction of that change between zero and one. Third, test an independent moving-window version. Evaluate the shared rank change on local centered 25-hour windows, weighted by the first timing test and tapered as modeled tidal variance contracts. The moving version removes the jump between fixed blocks. Keep tied values equal and do not create a pulse in flat water. Repeat clipping and temporal variation diagnostics.

Repeat both hydraulic and station combinations against unchanged observations, timing and DSM2 subsets. Require five-day and full-window mean RMSE and MAE reductions, gains on at least four dates per horizon, no individual deterioration over 5 percent and no lost competitor wins. Show both launch groups and all earlier loss sites, and drop one date or site at a time. Inspect daily error even on failure. Do not promote these retrospective comparisons to issued forecasts.

## Measured

Point-error statistics, temporal variation and clipping, weight distribution, RMSE wins against QUAL and holding.

## Results

Among 218 eligible station starts the median timing weight was 0.121. The two correlation approaches reduced paired five-day RMSE from 285.24 to 283.21 µS/cm. The moving calculation reduced mean absolute error from 236.74 to 234.99. The projection approach lowered RMSE to 281.50 but had two large losses.

The continuous calculation lowered paired full-window RMSE from 309.76 to 309.12 and mean absolute error from 255.30 to 254.60. Both the five-day and full-period RMSE improved on all six dates. The worst individual increases were 4.68 and 1.34 percent. Every omitted-site and omitted-date average still improved.

The two-week error at Port Chicago dropped from 1,821.55 to 1,811.50 and at Jersey Point from 221.41 to 218.34. Collinsville worsened from 1,146.93 to 1,147.69. The station combination beat holding on the same 139 of 213 full-period records by count. It beat QUAL on 19 of 21, including 13 of 15 better located comparisons. The matched averages were 576.87 versus 859.41, and 486.60 versus 616.17.

Across 2,989 station days every daily regional mean RMSE was lower for the continuous combination. Day one still had three losses exceeding 5 percent at Antioch, Sherman Island and Hunter Cut. Day 14 changed from 347.03 to 346.96. Average steps at the fixed block boundaries fell from 35.22 to 34.92 µS/cm but average steps over all quarters rose from 36.69 to 37.00. The continuous correction needed 218 negative values clipped, down from 398.

## Physics

When measured and modeled waves have opposite timing, adjusting amplitude can deepen a trough while the station is near its peak. Restricting the adjustment to repeated, similarly timed waves reduces that risk without modifying the simulated salt budget.

## Prediction

The continuous treatment passed the two main retrospective checks. Its gain on day 14 is very small. The histories are reused, forcing is reconstructed and an early forecast can still deteriorate.

## Decision

Retain the continuous and fixed-window correlation methods as research candidates. Test earlier data delivery and independent hydraulic conditions before considering a change to an issued product. Do not promote the projection method.

## Limitations

The projection is a consistency test. It cannot independently validate tidal phase, represent local salt mass or remove the influence of reconstructed forcing.

## Reproduction

Use the shared salt transfer guide with pinned local tide inputs. Regenerate the forecast hashes before opening the paired measurements and comparing the saved files.

## Record history

- 2026-12-30 · Recorded controls, acceptance criteria and exclusions before inspecting the new test results.
- 2026-12-30 · Repeated all six predictions and the full matched scoring process. The original controls matched and all 19 shared tests passed.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/salt-phase-trust-20261230.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/salt-phase-trust-20261230.json)
