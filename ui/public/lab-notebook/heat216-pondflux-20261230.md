# Do connected pools heat and cool the inland Delta?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/heat216-pondflux-20261230.html) · Bay-Delta water temperature · 2026-12-30 · completed

Adding atmospheric heat exchange to storage pools improves changes from day to day but increases average temperature error at all six original channels.

## Question

Does adding the missing atmospheric exchange over the ten modeled storage pools improve downstream temperatures under the same archived wind, air, radiation and water inputs?

## Method

These pools occupy about one sixth of the combined hydraulic surface. Opening flows carry their heat to channels, especially when tidal exchange reverses. A separate atmospheric balance for the pool inventory should allow surface warming and cooling to reach the rest of the network.

## Measured

Pair exact quarter-hour temperature measurements from six Delta sites on seven historical development starts, August through November 2026. Compare the leading previous point method, the simulated channels and holding on the same observations.

## Results

Registered before comparing these estimates.

On 50,345 measurements the mean channel error rose from 0.81555 to 0.82451°C. The point estimate moved from 0.54180 to 0.54262°C. Holding the last measurement scored 0.84688°C. The western and inland channel errors rose by 0.0122 and 0.0068°C respectively.

Daily change error fell from 0.25123 to 0.24987°C, while second-week point error rose from 0.64055 to 0.65512°C. Only three of seven channel starts improved.

The river law gave 0.84003°C and the lake law 0.81957°C in channels. The latter helped inland reaches by 0.0445°C while worsening the west by 0.0465°C.

Net energy over a forecast ranged from −1.94 to +1.09 petajoules across the ten pools. Gross exchange was 10.99 to 21.20 petajoules. The per-pool energy balance closed to within one part in ten million.

## Physics

The simulated heat budget includes all ten storage pools. A bank, wetland or partially covered surface can respond differently from equally exposed channel water. Hydraulic surface is an upper limit on the area directly exposed to wind.

## Prediction

Mean temperature, geographic balance and second-week tests fail for the primary formulation. The two limits also fail the common criteria.

## Decision

Reject a universal full-area surface law. Investigate prior heat storage, thermal layering and independent thermometers near storage.

## Limitations

No independent season, timely water observation receipts, instrument calibration error bounds or timing-matched competitor forecast. Keep every protected period closed.

These controls isolate the omitted term in the archived geometry. They do not verify actual wind shelter, marsh canopy or a well-mixed outlet.

## Reproduction

Run python -IB tools/validation/heat216_residence_20261230/audit_residence.py from the repository root to recheck the paired evidence. The reconstruction guide lists the earlier archive dependencies and replay commands.

## Record history

- 2026-12-30 · Registered the study before evaluating its new estimates at 2026-12-30T16:28:36.832763+00:00.
- 2026-12-30 · Reject a universal full-area surface law. Investigate prior heat storage, thermal layering and independent thermometers near storage. Recorded at 2026-12-30T16:45:06.227526+00:00.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/heat216-pondflux-20261230.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/heat216-pondflux-20261230.json)
