# Can water travel time protect a river when its thermometer drops out?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/delta-travel-temperature-20261230.html) · Bay-Delta water pathways · 2026-12-30 · completed

With Rio Vista's thermometer unavailable, limiting each correction by water travel time reduced average error there from 0.632 to 0.480 °C. When all eligible thermometers contributed, spreading over the full network still gave smaller errors overall.

## Question

Can temperature corrections follow likely flow paths and avoid warming or cooling the wrong side of a junction?

## Method

Compare two situations. In the first, every eligible thermometer can help initialize the model, including one at the forecast site. In the second, drop the target and one other thermometer together. For example, the Rio Vista and Old River at Highway 4 pair cannot help initialize either site in that run.

Use discharges in both directions over 25 hours before issue. Estimate travel time over each channel from its water volume and directional flow. Reduce the influence of distant starting temperatures according to the fastest available route. Keep all inflows, weather and subsequent signed water movements unchanged.

Also test averaging the thermometers directly by travel time, and reducing their influence only where the net current opposes the route. Compare with spreading temperatures over all active waterways and a previous correction that accounts for the water volume in each reach.

## Measured

Use 43,219 measured quarters in six earlier development runs and keep a further 7,994 from September 18 separate. Five original periods and the extra check cover 14 days. The November 19 start ends four hours early. Each station contributes its root mean square error in °C, then each period receives equal weight.

Only 42,602 original readings had a recent temperature to hold. All six sites had a thermometer reading exactly at issue on September 18. Holding uses the target gauge's measurement even where the solver is asked to do without it.

## Results

Across six starts, the original error was 1.052 °C. With all eligible thermometers, travel weighting lowered that to 0.959 °C and improved all six starts. With pairs withheld, it averaged 1.025 °C and improved five starts. October 18 was the exception. When Rio Vista was withheld, its six-period average improved from 0.492 °C to 0.480 °C. Spreading without a travel limit had raised it to 0.632 °C.

On the 42,602 readings with a recent temperature to hold, all eligible thermometers gave 0.937 °C with the travel limit, 0.845 °C with unrestricted spreading and 0.920 °C by holding. Travel weighting beat holding on days two to seven but lost on day one and in week two. With paired exclusions it scored 1.007 °C against the same 0.920 °C hold.

A second method averaged donors directly by travel time and passed the same numerical checks. It scored 0.947 °C with eligible thermometers and 1.020 °C with exclusions across the full six-period set. Limiting influence only when the net current opposed the route raised Rio Vista's average error by 12.8% with that gauge excluded. This breached the 5% limit.

With Rio Vista withheld, the two largest earlier misses shrank. On October 18 unrestricted spreading scored 1.033 °C and travel weighting 0.654 °C, still above the original 0.634 °C. On November 2 the error fell from 0.604 to 0.221 °C, also beating the original 0.253 °C. The shortest estimated routes from a contributing gauge were about 55 and 45 hours, respectively.

On September 18 the original error was 0.921 °C. With all six gauges available, simple spreading along connections scored 0.738 °C. The registered travel reduction scored 0.872 °C. With gauges withheld, those results were 0.792 and 0.903 °C. At Rio Vista itself, travel weighting held the error near the original 0.220 °C while unrestricted spreading raised it to 0.243 °C.

Holding the most recent reading scored 0.425 °C on the September check. With every gauge available, unrestricted spreading beat holding on day one, 0.304 against 0.344 °C, then lost in days two through seven, 0.683 against 0.402 °C, and in week two, 0.811 against 0.443 °C.

On that extra date, spreading still left the model 0.87 to 1.08 °C too cold on average at Holland Cut, Old River at Highway 4 and Turner Cut. It ran 0.20 to 0.40 °C too warm at the three western gauges. A regional difference persisted even after the restart. These measurements cannot distinguish heat exchange from different incoming water or unresolved channel structure.

All 92 new temperature adjustments ran. The largest relative heat accounting discrepancy was below nine parts per billion. Six synthetic tests passed. Old River at Highway 4 was absent from both October checks and its November 2 run lacked a recent temperature to hold.

## Physics

On September 18, the shortest estimated trip to Rio Vista from an eligible gauge in the paired test took 54 hours from Mallard Island. The registered rule reduced its influence substantially. That protected Rio Vista in this case at the cost of less adjustment elsewhere.

## Prediction

Travel weighting passed the registered checks and reduced six-period average errors at each site in both coverage settings. Its error remained higher than the simpler spreading method when all eligible readings were available. The separate September result shows that neither method consistently beats holding a recent reading.

## Decision

Keep the travel calculation for research where a thermometer goes missing. Retain full spreading as a separate comparison when data are available. Reject the net-current-only alternative. Do not change the operational solver on these results.

## Limitations

All 3,914 measurements eligible to inform initialization had later archive retrieval times. The calculation uses measurement time. The water inputs can also include later hydraulic information. September was new to temperature initialization but had previously been used in riverbed research. No reserved forecasts were examined.

A point thermometer can differ from the temperature of an entire channel. A flow averaged over a tide can connect paths that do not open in that order. The estimated travel times and the fixed 25-hour attenuation period represent assumptions about useful information. Actual water ages remain uncertain.

## Reproduction

Run the attached standard-library review on the saved summaries or repeat the experiment with the trusted water caches and separate measurement archive. All seven runs must match the original temperature control at every saved channel and time.

## Record history

- 2026-12-30 · Registered before calculating travel adjustments or inspecting the additional September 18 temperature results.
- 2026-12-30 · The synthetic reversal check initially used an incorrect expected fraction. For a reverse flow of one against three, the registered net imbalance divided by total flow is one half. Corrected only the test expectation. No solver, method or acceptance threshold changed.
- 2026-12-30 · Recorded all seven periods and the two availability settings. The original travel rule passed the safeguards. Retain it only for further research and keep the full-data comparison separate.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/delta-travel-temperature-20261230.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/delta-travel-temperature-20261230.json)
