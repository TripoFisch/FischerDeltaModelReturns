# Does clock correction transfer to a station forecast outside the six hydraulic dates?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/salt-lunar-transfer-20261230.html) · Whole-system quality assessment · 2026-12-30 · completed

The timing rule helped some station forecasts but failed to transfer consistently across years. Hydraulic and station predictions need separate validation.

## Question

Can the same timing rule improve a forecast made only from the history at the gauge, including spring and autumn of earlier years?

## Method

Use only the same 13 prior public station histories and their shifted-week starts. Use the existing mean of the lag and guarded echo. Freeze predictions from prelaunch observations only. No hydraulic series, transferred outcomes, or model training on observations after issue. A different earlier calendar tests portability of the timing method and cannot validate a hydraulic forecast.

Apply the same three-cycle wave and rate midpoint computed from the station prediction instead of hydraulics. Compare that direct correction, its gradual double M2 start, and the constant half effect. For a different physical alternative select the half-wave common to the component estimates. Infer the wave and rate midpoint separately for lag and guarded echo. At each quarter retain only same-direction changes and apply the smaller absolute correction to the original mean. Use the same 120-hour fading and nonnegative floor. Do not change estimate availability.

Use the existing 3354 historical controls and score definitions with matched DSM2 subsets only where available. Include five days, complete period, day one, day 14 and the earlier shifted week. Compare spring and autumn 2017 and 2018 separately from 2022 and 2023 and the six recent dates. Require lower dense RMSE and MAE in both later groups for the main windows, no large station losses or lost holding or competitor wins, and no reversal in the earlier week. Retain failures and changed counts.

## Measured

Matched errors, eligibility and wins, including comparison with persistence and the 21 and 15 QUAL matches.

## Results

In the 2022 and 2023 group the direct shift lowered five-day error from 161.71 to 159.28 µS/cm and full error from 283.48 to 282.81. In 2017 and 2018 it increased both, from 179.91 to 180.01 and 203.28 to 203.40. The gradual transition also worsened both early results.

On the six recent starts the direct shift lowered five-day error from 340.49 to 338.10, with three large station losses. Across both weeks it increased error from 398.18 to 398.25. Half strength improved both averages to 338.39 and 397.87 with no large loss. Requiring agreement between components left one large five-day loss.

On day one of the six recent starts half strength reduced 281.74 to 280.00. On day 14 the difference was only 483.97 to 483.94. When launched a week earlier all four shifts worsened the average seven-day error across those recent starts. Half strength gave 326.89 versus 325.90 and lost a win over holding.

Against DSM2 QUAL the half shift won 15 of 21 five-day and 14 of 21 complete comparisons. It won 9 of 15 complete comparisons on stricter positions but its mean error was 672.22 versus 616.17 for QUAL. Holding lost to half strength on 136 of 213 recent full windows.

## Physics

The station projection already follows locally observed tides. A correction useful for a misplaced hydraulic wave can move a station estimate away from the next peak.

## Prediction

The apparent five-day improvement failed a shifted-week check. Earlier dates test station forecast transfer only. No paired hydraulic fields were used.

## Decision

Reject unqualified station shifts, including the gradual, half and agreement variants. Preserve the hydraulic and station findings separately. Test whether the duration or predictability of a correction can be inferred before launch.

## Limitations

All starts have been used before and earlier weeks can overlap. No additional hydraulic runs or new competitor coverage are available on the earlier dates.

## Reproduction

Run the station transfer guide. Both runs reproduced 26 forecast sets each, covering 883 station starts, prior controls and all score files. The combined suite passed 48 tests.

## Record history

- 2026-12-30 · Recorded controls, acceptance criteria and exclusions before inspecting the new test results.
- 2026-12-30 · Repeated all 13 starts and preceding weeks under the original observation restrictions. Confirmed an exact equality between the unmodified forecast and the mean of the two component estimates.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/salt-lunar-transfer-20261230.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/salt-lunar-transfer-20261230.json)
