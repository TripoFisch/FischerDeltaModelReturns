# Do connected pools heat and cool the inland Delta?

Registered 2026-12-30T16:28:36.832763+00:00.

Does adding the missing atmospheric exchange over the ten modeled storage pools improve downstream temperatures under the same archived wind, air, radiation and water inputs?

These pools occupy about one sixth of the combined hydraulic surface. Opening flows carry their heat to channels, especially when tidal exchange reverses. A separate atmospheric balance for the pool inventory should allow surface warming and cooling to reach the rest of the network.

Apply only to the well-mixed pools with a verified [stage-area inversion](ponds.md), leaving every channel heat law and all water flows unchanged. Update each pool after transport with its actual end volume and wet surface area. Skip dry or unsupported volumes and count them. Advance the same flux laws at substeps limited by the existing exchange stability criterion, without changing the water inventory. Add the net heat to the model ledger and independently compare applied power to the temperature increments. Require all water temperatures between −2 and 45°C, finite and accounted at relative error below 1e-7. Record net heat by pool and separate heating from cooling. No pre-issue change, no observed post-issue weather.

Use the existing equal flux blend as primary. Two distinct alternative limits use the river equation only or lake bulk equation only for the pool, keeping all weather identical. Retain the previous channel and station controls, shared clock and forecast gates. Record inland and western effects, daily change error and late forecast. No comparison against a temperature observed inside a pool unless an independently verified gauge is established in another study.

See [shared controls and decision criteria](design.md).
