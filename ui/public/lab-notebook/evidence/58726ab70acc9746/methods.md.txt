# How the upstream transfer test works

At 08 UTC on May 26 through June 16 and July 1 through November 19, start one fourteen-day forecast. Keep each trajectory intact. The two sets have 22 and 142 daily starts per year. Targets end at 08 UTC, with at least 18 valid hourly observations per daily mean. A forecast needs that daily support at launch plus an observation within the last two hours. Each gauge-day gets equal weight. In the output files, spring and summer identify the two starting periods. The latter includes autumn.

The California Department of Water Resources [California Data Exchange Center](https://cdec.water.ca.gov/) reports the hourly and event series. We kept exact hourly samples. Measurement timestamps precede or equal the cutoff. We cannot establish when records reached the agency or whether they were subsequently revised.

* The Sacramento temperature path uses Keswick (KWK), above Clear Creek (CCR), Balls Ferry Bridge (BSF), Bend Bridge (BND) and Red Bluff Diversion Dam (RDB). The discharge sites are KWK and BND. RDB lacked a corresponding flow record.
* The Feather path uses Thermalito Afterbay (FTA), FOW and Gridley (GRL). The measured release is THA, with downstream discharge at GRL. Thermalito temperature and regulated flow are separate observations.
* Sensor 25 is water temperature, 20 discharge, 85 regulated release and 15 storage. The Shasta (SHA) and Oroville (ORO) series represent reservoir storage. Reported U.S. units were converted before analysis.
* Air comes from the [earlier regional weather archive](../bay_hybrid_20261228/weather.md). A single GEFS control started 20 hours before water issue supplies three air values per day. Checks on field and index modification times require both by issue. A common air estimate is only a proxy for conditions along different rivers.

An annual and semiannual harmonic curve represents each prior warm season. Its fitted curve and the daily persistence of departures give the seasonal control. Two other controls keep the latest hourly value or the last daily mean. The primary models were chosen for the smallest pooled 2023 RMSE, with no guarantee of being the best in either river. [Fitted values](source-fits.json) all use the earlier calendars.

## The chosen estimates

For **fortnight**, a measure of recent temperature movement controls how far the release can relax toward its seasonal expectation. Over fourteen prior days, calculate fourteen times the mean squared day-to-day change. Divide by that quantity plus the squared mean departure from the historical seasonal curve. A weight near zero holds the release close to its present temperature. A higher weight admits more of the forecast seasonal change. An unusual but stable cold release therefore persists.

To forecast a downstream station, begin with its measured temperature difference from that release. Adjust the difference for the projected change in air temperature relative to the release. Scale the contact with the atmosphere using the square root of median release flow divided by present release flow, bounding the resulting exchange fraction at one. Use the reference coefficient if flow is missing, or hold locally if the inlet temperature is unavailable. The heat response was fitted to changes rather than absolute levels. It does not prove any water depth or hydraulic route.

For **local_average**, start from the seasonal release forecast. Fit the time split of the arriving water between consecutive upstream days. Combine two treatments of the downstream flow difference with equal weight. One keeps the present difference unchanged. The other relaxes its anomaly toward the prior seasonal difference. This is a daily balance estimate. It cannot predict a sudden upstream operational change or tributary surge from future measurements.

## Other experiments

The names below follow the [full trial table](trials.md). Each linked plan records the comparison before evaluation.

* [Local air](response-plan.md) compares direct, smooth and fading. [Chain](chain-plan.md) compares current, previous and split. [Path exposure](parcel-plan.md) compares constant, root and inverse.
* [Local discharge](hydrograph-plan.md) uses repeat, damp and median. [Schedule](schedule-plan.md) uses add, ratio and common. [Flow routing](routing-plan.md) uses delay, channel and paired.
* [Thermal increments](changes-plan.md) compares change, propagate and stationary. [Change along a path](gradient-plan.md) uses plain, square and full.
* [Departure from normal](shift-plan.md) uses quadratic, gaussian and finite. [Transport of that change](release-plan.md) uses progress, season and reserve. [Release decisions](operators-plan.md) tests operator, calendar and incline.
* [Reservoir exchange](turnover-plan.md) compares reservoir, skin and historic. [Matched past conditions](analogue-plan.md) compares neighbor, similarity and joint. [Storage scaling](storage-pressure-plan.md) uses proportion, area and threshold.
* [Variability](buffer-plan.md) compares spread, weekly and fortnight. [Recent errors](adapt-plan.md) uses one, three and seven. [Volume and prior flux](filling-plan.md) compares outlet, volume and departure. [Flow outages](continuity-plan.md) uses volume_safe, season_safe and pressure_safe. [Local balance](coherence-plan.md) uses local, local_cycle and local_average.

## Protection against misleading gains

Against each control the point forecast must improve both RMSE and mean absolute error over all fourteen days and the second week separately. Day fourteen RMSE and the overall 90th percentile absolute error must not increase. No station's RMSE may worsen by more than 5%. Repeat by year, calendar and river, with 0.3°C shifts to prior temperatures, 5% discharge shifts and [clock alternatives](clock-plan.md). All reported target values within physical bounds remain in the primary test. Relative gains within a heavily repeated event do not imply the same result on a new event.

The fixed interpretation is UTC minus eight hours for the JSON labels. Summer query windows began at 23:00 on the preceding date. At the autumn change each of 14 reporting series in each year had 23 distinct on-hour labels, the first at 01:00. Both date fields agreed. The query behavior does not establish a different observation clock. We tested a civil-time interpretation with a conservative cutoff and a separate one-hour embargo. Neither changed the operating data adapter. The [held comparison](challenge-plan.md), [temperature windows](exposure-plan.md), [stability](stability-plan.md) and [intervals](bands-plan.md) all have separate criteria.

Only scripts, receipts and results are published here. Rechecking the published outputs and reconstructing the frozen acquisitions are described [separately](reproduce.md).
