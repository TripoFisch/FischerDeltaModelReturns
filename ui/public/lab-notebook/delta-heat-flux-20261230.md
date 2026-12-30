# Which way should a measured temperature difference travel?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/delta-heat-flux-20261230.html) · Bay-Delta water pathways · 2026-12-30 · completed

Tracing a measured difference back into the channels supplying a thermometer improved all six stations when pairs were withheld. The same method with the local readings included amplified a September miss at Rio Vista. None passed both configurations.

## Question

Can flow direction and the renewal of incoming water reduce the harm from transferring an early temperature measurement to a different channel?

## Method

Retain historical flow, temperature, atmosphere and prescribed boundary series. Each trial changes temperature in wet water stores after the first 25 hours of warmup, without further thermometer updates. Compute directional flow weights from the preceding 25 hours of the same hydraulic run.

Use incoming water to carry the measured difference, or restrict transmission to the flow that reverses across the same opening. For the third test, trace the water supplying a station back into upstream channels. Dilute the estimated anomaly where water enters or leaves the modeled network.

## Measured

Use the two donor configurations, seven development starts, six thermometers, matched final 25 hours and acceptance checks of the prior early restart. Report the effect at each station, including Rio Vista and Holland Cut.

## Results

Across 39 station and start pairs and 3,875 measurements, the original final warmup error was 0.922°C. The previous unrestricted and volume-limited updates gave 0.757 and 0.854°C with eligible donors, or 0.871 and 0.903°C with paired stations withheld.

Following incoming flow gave 0.829°C with eligible donors and 0.881°C with pairs withheld. Sharing only reversible flow gave 0.877 and 0.911°C. Both won four of seven dates in each configuration.

Tracing the supply upstream reduced error to 0.687°C with eligible donors and 0.801°C with pairs withheld. Each won six starts and reduced error after omitting any one date. With paired stations withheld, western error fell from 0.611 to 0.513°C and inland from 1.315 to 1.154°C. Every station improved.

Holland Cut illustrates why direction mattered. Withholding its pair raised error from 0.935 to 1.060°C when transferring downstream. Tracing the supply back instead lowered it to 0.808°C. The mean early change went from 0.229°C of cooling to 0.730°C of warming.

On September 18 at Rio Vista, error increased from 0.354 to 0.496°C with upstream inference and local readings included. Excluding Rio Vista and Old River together gave 0.319°C. The comparison tests an entire pair and cannot identify a faulty instrument.

All 84 updates satisfied the heat and water checks. The largest relative heat budget residual was below 0.00000001. All seven split controls and eligible donor lists matched the earlier experiment.

## Physics

The source reconstruction traces observed differences upstream only while estimating initial temperatures. The water solver then carries them forward. The direction changed both the sign and the size of the effect at Holland Cut.

## Prediction

Upstream inference met all checks at withheld pairs, but the local configuration increased September 18 Rio Vista error by 39.9%. The other two methods also missed the safeguards.

## Decision

Reject a general rollout. Test whether a local observation represents the incoming water over an entire tidal cycle before letting it control the upstream state. Keep the original water model unchanged.

## Limitations

These are historical diagnostic calculations. Measurement timestamps precede the restart but the archive was retrieved later.

The first day provides model comparisons for initialization. No measurement after that day may enter the forecast state.

Unknown temperatures outside the graph are assigned zero adjustment. Positive inflow and outflow are averaged separately over the first 25 hours, so the sequence of reversals is lost. Every donor reading was archived after its synthetic restart.

## Reproduction

Use the existing seven private warmup cases with the measured water archive and original early restart controls.

## Record history

- 2026-12-30 · Registered the directional transfer rules, station exclusions and acceptance checks before calculating the new results.
- 2026-12-30 · All three directions completed on the seven open dates. No method met the requirements with and without local observations.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/delta-heat-flux-20261230.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/delta-heat-flux-20261230.json)
