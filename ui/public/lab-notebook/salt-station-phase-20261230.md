# Can the timing test help without later hydraulic forcing?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/salt-station-phase-20261230.html) · Whole-system quality assessment · 2026-12-30 · completed

Station history alone recovered part of the missing salt swing. Every tested correction lost accuracy on the recent week-earlier check, and all five had at least one large five-day miss.

## Question

Does the timing rule still help when the only predicted wave comes from prelaunch gauge histories?

## Method

Use the fixed 13 original station starts and the same 13 starts shifted one week earlier. No hydraulic predictions or new gauges. Use the lag and guarded echo equal average as the unchanged baseline. Gate updates on three preceding 25-hour blocks as in the phase study, with the same 75 readings and at least two days. Use only the shape component of each adjustment. Keep the station estimate's existing background. Test fixed timing agreement, continuous agreement and common shape alone. Use the 120-hour relaxation and nonnegative output.

Two alternative mechanisms address missing amplitude without assuming a common mean bias. For a phase-resistant variant rescale the station wave toward the median observed interdecile spread of the preceding days, limited to half the inferred relative change and no more than a factor of two final amplitude. For a component disagreement approach adjust only the half of the continuous shape departure supported by both lag and echo receiving the same signed adjustment, with the lesser absolute magnitude. Exclude later sensor data from predictions. Recreate the same 3,354 historical comparison controls and only open labels after verification of forecast receipts.

Compare with holding, the unmodified station wave and the known 21 and 15 DSM2 matches. No blending with hydraulic data. Test dense five-day, whole and week-earlier intervals, each calendar and daily scores. Require both mean errors to fall in both later groups at both main horizons, no greater than 5 percent regression by station-start, no reversal on week-earlier trials and no loss of competitor wins. Show early and later dates separately.

## Measured

Dense equal station-start RMSE, absolute error, large increases and competitor records in µS/cm.

## Results

On 210 recent five-day records the common shape reduced mean station RMSE from 340.49 to 333.87 µS/cm. Fixed and moving timing estimates scored 335.08 and 334.95. The range and component agreement alternatives scored 333.47 and 338.10. All improved absolute error too.

At Rio Vista on November 2 the common shape worsened five-day error by 27.9 percent. Fixed timing worsened it by 14.9 percent and moving timing by 12.5 percent. Even the component agreement change worsened it by 5.03 percent.

The moving correction improved the full 2026 window from 398.18 to 396.64, and the 2022 and 2023 window from 283.48 to 282.77. The recent earlier-week test worsened from 325.90 to 326.08. The previous two calendar groups improved.

On 21 matched full intervals the moving station forecast scored 720.49, compared with 859.41 for QUAL. Restricting to the 15 better located comparisons reversed that result to 668.40 against 616.17. Those five sites favored the station forecast on average over the first five days, 527.56 against 606.86.

## Physics

A station can repeat a characteristic tidal swing even without additional hydraulic inputs. Unusual flow or salinity changes can make the previous tidal envelope misleading.

## Prediction

These are reconstructed station forecasts, using only recorded prelaunch timestamps. The main average improved, but the shifted dates and Rio Vista demonstrate transfer risk.

## Decision

Reject applying any of the five adjustments everywhere. Test whether each station can identify useful corrections from an earlier prediction inside its own available history.

## Limitations

Station predictions use archive revisions timestamped before issue. Receipt time remains unknown. The comparison with DSM2 has different inputs and does not prove relative operational forecast skill.

## Reproduction

Repeat the station-only study and earlier self-test with the common guide. Verify controls and hashes before scoring.

## Record history

- 2026-12-30 · Recorded controls, acceptance criteria and exclusions before inspecting the new test results.
- 2026-12-30 · Confirmed the original comparison rows, 31 synthetic and historical tests and identical receipts and score files in separate scratch folders.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/salt-station-phase-20261230.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/salt-station-phase-20261230.json)
