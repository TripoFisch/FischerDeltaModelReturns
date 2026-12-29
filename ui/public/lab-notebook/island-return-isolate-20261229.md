# What does each Upper Jones drain contribute to the simulated conductivity error?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/island-return-isolate-20261229.html) · Delta water sources · 2026-12-29 · completed

A separate removal at each outlet distinguishes how the two assigned concentrations affect Middle River. Discovery Bay was checked on its modeled pool only.

## Question

Is one of the two recorded outlets disproportionately affecting downstream concentrations?

## Method

Keep all water and turn off one drain's input concentration at a time, then both together.

## Measured

Error and concentration response at supported gauges and the modeled Discovery Bay pool.

## Results

Removing input salt while leaving water unchanged shifted mean Middle River conductivity by -0.05 µS/cm at node 115, -10.46 at 121 and -10.51 at both. The combined removal shifted Bacon by -0.15, Grant Line Canal by -2.37 and the Discovery Bay pool by -0.30. The largest discrepancy between summed shifts and the combined removal on the reported paired sites was 0.000233 µS/cm.

Removing salt at node 115 changed mean error from 433.93 to 433.86 µS/cm on 233 scored periods. 100 improved and 0 deteriorated by more than 5%. Across seven overlapping lead windows, 0 exceeded that loss limit. The eight withheld sites averaged 818.70 against 818.71 previously.

Removing salt at node 121 changed mean error from 433.93 to 433.40 µS/cm on 233 scored periods. 123 improved and 7 deteriorated by more than 5%. Across seven overlapping lead windows, 52 exceeded that loss limit. The eight withheld sites averaged 817.93 against 818.71 previously.

Removing salt at both outlets changed mean error from 433.93 to 433.34 µS/cm on 233 scored periods. 123 improved and 7 deteriorated by more than 5%. Across seven overlapping lead windows, 54 exceeded that loss limit. The eight withheld sites averaged 817.92 against 818.71 previously.

Middle River moved from 53.24 to 53.20, 47.16, 47.13 µS/cm. Bacon Island moved from 94.25 to 94.25, 94.10, 94.10 µS/cm. Grant Line East moved from 134.42 to 134.42, 134.42, 134.42 µS/cm. Grant Line Canal moved from 132.06 to 131.94, 131.54, 131.43 µS/cm. These numbers follow the order above. At Middle River and Bacon Island, holding averaged 24.98 and 48.21 respectively.

Before these changes Sturgeon beat the last reading at 96 of 231 periods and DSM2 QUAL at 14 of 21. Paired error was 853.08 against QUAL at 859.41 µS/cm. Removing salt at node 115 gave 96 wins over holding and 14 against QUAL, with paired mean error 853.07 µS/cm. Removing salt at node 121 gave 96 wins over holding and 14 against QUAL, with paired mean error 851.09 µS/cm. Removing salt at both outlets gave 96 wins over holding and 14 against QUAL, with paired mean error 851.08 µS/cm.

## Physics

These numbers isolate the loading prescribed at each modeled return. They cannot identify the unmeasured water quality of a real pump today.

## Prediction

Holding and paired competitors answer separate questions and lack direct support inside Discovery Bay. The simulated source removals cannot be promoted as forecasts.

## Decision

Reject freshwater replacement at the two nodes. Check the source concentrations independently of their receiving station.

## Limitations

Turning off all salt in incoming water is deliberately extreme and cannot be an operational policy.

## Reproduction

Run the accompanying source study scripts from the guide against trusted experimental histories. Verify the compact evidence independently.

## Record history

- 2026-12-29 · Registered before inspecting the new numerical results.
- 2026-12-29 · Completed six exact controls and 18 independent concentration removals.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/island-return-isolate-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/island-return-isolate-20261229.json)
