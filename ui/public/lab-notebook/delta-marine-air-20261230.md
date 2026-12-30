# Can forecasts track the movement of marine air across the Delta?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/delta-marine-air-20261230.html) · Bay-Delta water pathways · 2026-12-30 · completed

Across seven historical forecasts, changing the local weather pattern according to predicted eastward wind made air temperature, dew point and cloud forecasts worse. The nearest forecast cell improved raw air temperature but its dew point was too low by 3.45 °C on average.

## Question

Do forecast changes in local air and humidity improve on repeating the previous week's spatial pattern at the actual weather stations?

## Method

Keep the earlier issue clocks and central weather. Compare a station's recent pattern with the local differences forecast by one weather cycle. Test whether the distance traveled by eastward wind over six hours indicates when the local pattern should change.

Check the same central and station forecasts against the earlier archive and published weather file times. Convert wind direction and speed into eastward velocity. Estimate how much of the 70 km weather footprint a parcel might traverse in six hours. Use that fraction to blend the earlier station contrasts and forecast contrasts.

Use the previous week's measured hourly patterns as the comparison. Also test forecast contrasts alone, a fixed half blend and a blend giving each distinct forecast cell equal weight. Compare the original unadjusted forecasts separately. Never use later readings to update predictions.

## Measured

Use all seven open dates, three airports and Rush Ranch. Report matched errors by station, variable, date and lead.

At each forecast time use the median of measurements within 30 minutes, then repeat within 15 minutes. Require half the expected samples within each period, weight stations equally within a date and then weight dates equally. Temperature and dew point use °C. Cloud is a fraction. Wind uses m/s.

## Results

The main method raised the air temperature error from 4.214 to 4.319 °C across 2,575 matches and dew point error from 3.146 to 3.303 °C across 2,577. Cloud error rose from 0.291 to 0.303 across 2,232 matches. Air improved on three starts and dew point on one. No atmospheric alternative passed, including when the matching window narrowed.

On September 18 the air error rose from 3.669 to 3.977 °C and dew point error from 2.457 to 2.972 °C. The wind calculation predicted an average replacement fraction of 83% over that forecast period.

Raw central and nearest GFS air errors were 4.174 and 4.101 °C. On day one the nearest forecast scored 2.292 °C and the central forecast 2.449 °C, while the regional calculation with its observation correction scored 3.231 °C. Nearest-cell dew point error instead rose to 5.209 °C with a dry bias of 3.446 °C.

Where a recent observation could be held, the main method scored 4.304 °C on air and 3.291 °C on dew point, compared with holding at 6.757 and 3.451 °C. The earlier spatial method remained closer at 4.201 and 3.126 °C on those same observations.

Only three full periods at Rush Ranch qualified for the wind direction check. Across 333 matches, the central forecast gave 2.108 m/s eastward wind error and agreed with the observed eastward versus non-eastward direction about 63% of the time. Four forecast vectors matched independent NOAA component samples within 0.061 m/s per component.

## Physics

Eastward wind alone gave too little information about which air mass was present. The forecast wind could be reconstructed accurately from the archive, but agreement with measured wind was limited. The errors in differences between stations also rose.

## Prediction

None of the weather changes reduced air and dew point errors reliably together. The large day-one gap for unadjusted air motivates a separate test of how the first forecast joins the observed record.

## Decision

Reject this wind-based blend and its alternatives. Leave the water model unchanged.

## Limitations

Conditions reconstructed from later archives cannot demonstrate issue-time operational availability.

Travis and Rush Ranch occupy the same forecast cell. Rush Ranch supplied enough observations for only three full periods and has no cloud series. Station cloud readings and grid cloud estimates differ in area and duration. Very light winds have uncertain direction. The marine boundary itself was not observed.

The underlying weather files predated each issue. The compact point forecasts were retrieved later. None of the 66 held air, dew point or cloud readings had confirmed retrieval by issue. No prospective score or water temperature improvement can be inferred.

## Reproduction

The guide describes the isolated source collection, archive checks and separate prediction and measurement steps. The public summary checks need no private database. A second reconstruction from the saved inputs reproduced the evidence files exactly.

## Record history

- 2026-12-30 · Registered the station tests and fallback rules before evaluating candidates.
- 2026-12-30 · A coordinate check found a shared western forecast cell. Recorded a distinct-cell sensitivity without altering the primary average or decision rule before scoring.
- 2026-12-30 · Completed all seven weather comparisons, wind checks and the shorter timing sensitivity. The forecast alternatives failed the combined criteria.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/delta-marine-air-20261230.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/delta-marine-air-20261230.json)
