# Which forecast follows observed offshore wind direction after the native forecast ends?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/bay-wind-verification-20261231.html) · Bay and coastal interfaces · 2026-12-31 · running

A pre-issue archive now holds both buoy forecasts for all 336 hours. The first changed coastal target is 2 January 2027 at 04 UTC. The measured test remains pending.

## Question

How well does the existing held wind compare with the two new forecasts at offshore buoys? Can an independently measured trajectory be verified?

## Method

Freeze the San Francisco coast site forecasts at buoys 46013 and 46026 for every exact hour strictly after 06 UTC 31 December 2026 and through 06 UTC 14 January 2027. Use nearest coastal mesh nodes within 5 km, no substitution. Report source latitude, longitude and height. Publish clear separate near-source and changed-tail comparisons against an identical valid-time set.

Use NDBC's own WSPD10 derived ten metre wind speed and the same-time true bearing WDIR from the station's standard meteorological file. Reject missing, malformed or conflicting observations. Use the reported WSPD at its actual sensor height as an additional comparison. Preserve station and product hashes, timestamps of publication if supplied, local capture times and a first-observed-value ledger with later revisions separately visible. No backdated forecast or filled observation.

Compute vector root mean square error and the absolute and signed circular bearing errors at each location. Use a common direction set when the observed speed and every compared forecast exceed 1 m/s. Include the count below the threshold. Diagnose each provider against its reported measurement time. Do not pool geography, forecast stages, heights or instrument types. Compare the locked GFS source alone even in the near-term period as a separate diagnostic. Compare persistence with the last complete buoy vector captured at or before the actual deadline.

The complete 14-day study requires time to elapse. Preserve paired counts and incomplete hours. Require at least 80 percent valid changed-hour coverage at each site before considering an aggregate direction verdict. A forecast improvement would require lower vector error and lower absolute angular error at both sites against the held control, plus a separate test on other launch dates. A single issue is insufficient for promotion.

Check NOAA AOML real-time surface drifters and available regional archives in the physical domain. Do not treat a drogued instrument as an arbitrary one-percent windage float. Score a real track only if identity, timing, drogue, launch, geography and physical regime can be defended. Keep unresolved cases out of skill estimates.

Retain every native observation timestamp. In addition to the primary exact-hour comparison, produce a secondary all-times comparison by linearly interpolating the forecast components between their adjacent sealed hourly values to each exact observation instant. Never interpolate a measurement. Keep this secondary result separate and require common valid hours. Report matching counts for both so an instrument at minute 50 does not disappear silently.

For an aggregate bearing verdict require at least 233 of the 291 changed coastal hours to have a valid vector and direction at each buoy. Count a direction only if observation and all forecasts, including persistence, exceed 1 m/s at that time. Raw-height checks and interpolated forecast checks remain diagnostic. Keep the fourteen daily totals and split day two at the source boundary.

## Measured

Overall and paired availability by period, angular and vector errors, number of invalid or revised readings, and GPS support. Record a separate no-score finding whenever no compatible trajectory exists.

## Results

Registered before acquiring current buoy values or inspecting location coverage. The first nominal scoreable offshore change is 2 January 04 UTC.

Captured the initial observation files at 04:10 UTC and sealed the forecasts at 04:17:21 UTC on 31 December 2026. Both buoys last reported a complete vector at 03:40 UTC. Their nearest model nodes are 1.45 km and 1.33 km away, in station order. No future observation pair was eligible at issue.

The initial NOAA real-time inventory found 756 usable GPS fixes in its broad latitude band and none in the regional longitude window. Scripps metadata stopped in April 2026. Neither sample can validate the new trajectory experiment.

Seven offline checks passed, covering direction signs, wraparound, calm periods, issue timing, provisional records, data revisions, clock splits, missing values, interpolation and altered or late forecasts.

The second collection matched five of six elapsed hours for both wind quantities at each buoy. The first modified hour is still in the future.

## Physics

Wind direction is meaningful only at adequate speed. A single exposed buoy differs from a model grid point. The ocean and Bay providers report surface forcing while NDBC derives a ten metre speed from a lower instrument. Keep the raw speed as a sensitivity check.

## Prediction

The first genuine coastal change occurs at 04 UTC on 2 January. Earlier buoy readings can diagnose the sources only. Bay-only changes cannot be called coastal wins. Actual GPS tracks require support at a matching position and time and a defensible drogue and windage model.

## Decision

Await measured hours. Keep the study separate from the operational scorecard.

## Limitations

The prescribed hydrodynamic files predate the correction. This experiment isolates the direct wind contribution, without changing the historical fit or producing a new hydrodynamic forecast.

## Reproduction

Use the private numerical snapshots and primary NOAA sources. Record real completion times and hashes for all frozen products.

Use the verification and offline reproduction commands in the handoff study. Confirm the locked manifest hash and issue times before reading any observation.

## Record history

- 2026-12-31 · Registered the fixed two-buoy test, height sensitivity, observation vintage and missing-data policy before issuing forecasts.
- 2026-12-31 · Before observation collection, reserved a separate analysis at instrument report times in case the derived and standard products do not align with hour boundaries.
- 2026-12-31 · Before the 06 UTC issue, clarified that the 80 percent standard applies to both vector coverage and the common eligible direction count. A quiet period can postpone the directional verdict.
- 2026-12-31 · The issue is frozen. All eligible future measurements remain separate from the forecast files. Aggregate assessment awaits 14 January at 06 UTC and subsequent gauge reporting.
- 2026-12-31 · Recorded early observation coverage only. Retain all forecasts as originally sealed.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/bay-wind-verification-20261231.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/bay-wind-verification-20261231.json)
