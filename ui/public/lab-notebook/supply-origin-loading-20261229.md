# Could removing salt from incoming water account for the observed errors?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/supply-origin-loading-20261229.html) · Delta water sources · 2026-12-29 · completed

Freshening the supply at the boundary cannot explain all three salt errors. Removing salt from island drainage helps some stations and hurts others. Doing the same at Sacramento severely damages Hood.

## Question

If the water keeps moving and one source carries no salts, how much can that change the conductivity comparison?

## Method

Reproduce the native control, then set only the named drain, Sacramento or Vernalis concentrations to zero in separate replays. Keep the original startup, future water and 43 candidate observation locations. The two other boundary records at nodes 150 and 151 remain outside the drain group.

## Measured

Average station root mean square conductivity errors on the same timestamps, with at least 24 accepted readings. Compare against holding the last reading and the matching DSM2 QUAL samples separately. Check the eight sites excluded from the prior update and list all adverse records exceeding 5%.

## Results

Middle River received a modeled 1.98% of its water from new drainage. Yet suppressing that source shifted the mean conductivity by 26.50 µS/cm, over five times the effect of suppressing Sacramento salt. At Bacon Island the two source effects were nearly equal. The water fractions alone would give a misleading ranking.

Island drainage with zero salt changed mean station error from 433.93 to 458.80 µS/cm across 233 scored station periods. 120 improved and 78 deteriorated by more than 5%. Wins over the last reading changed from 96 to 106 of 231. Across seven overlapping lead checks there were 520 losses above 5%.

Sacramento with zero salt changed mean station error from 433.93 to 442.45 µS/cm across 233 scored station periods. 111 improved and 40 deteriorated by more than 5%. Wins over the last reading changed from 96 to 87 of 231. Across seven overlapping lead checks there were 245 losses above 5%.

Vernalis with zero salt changed mean station error from 433.93 to 461.22 µS/cm across 233 scored station periods. 67 improved and 49 deteriorated by more than 5%. Wins over the last reading changed from 96 to 84 of 231. Across seven overlapping lead checks there were 278 losses above 5%.

Bacon Island had average bias 66.30 µS/cm. Setting the named drain concentrations to zero shifted the modeled average by -13.04 and changed root mean square error from 94.25 to 84.20. Removing Sacramento salt shifted the average by -13.22 and removing Vernalis salt by -0.002.

Middle River had average bias 38.22 µS/cm. Setting the named drain concentrations to zero shifted the modeled average by -26.50 and changed root mean square error from 53.24 to 40.80. Removing Sacramento salt shifted the average by -5.07 and removing Vernalis salt by -0.022.

Hood had average bias -6.80 µS/cm. Setting the named drain concentrations to zero shifted the modeled average by -1.76 and changed root mean square error from 11.12 to 11.98. Removing Sacramento salt shifted the average by -122.33 and removing Vernalis salt by 0.000.

In the three compatible DSM2 QUAL replay comparisons, the original Sturgeon mean was 853.08 µS/cm against 859.41. Drain removal gave 846.35 and 15 wins in 21. Sacramento removal gave 851.21 and 15 wins in 21. Vernalis removal gave 853.07 and 14 wins in 21. The original model won 14 of 21 at each lead. With fresh drains, wins slipped to 13 over days one to five but rose to 17 in week two. The displaced Emmaton comparison remains excluded.

With zero salt entering from named drains, the average error at the eight withheld sites fell from 818.71 to 815.06 across 48 periods. Five periods worsened by more than 5%. At Tom Paine Slough on the last day of the November 2 run, error rose from 482 to 2,583 µS/cm. Removing Sacramento salt raised the average error at Hood from 11.12 to 134.93 across all six periods.

Holding the last reading averaged 48.21 µS/cm at Bacon Island and 24.98 at Middle River. Each site beat holding once in six runs before suppressing drain concentrations and twice afterward. Totals count any strictly lower error, even very small changes.

Every unchanged control reproduced the archived model output exactly. No sampled concentration became negative. The largest relative budget discrepancy was 3.40e-9.

## Physics

The water rates remain unchanged. Each experiment isolates the effect of one prescribed incoming concentration during the replay. Existing water can already contain salt from these same sources.

## Prediction

No removal clears the 5% site protection rule. The forcing is retrospective. A change in the average does not establish an operational gain.

## Decision

Reject all three zero-salt scenarios as model changes. Retain the original supply and test earlier storage, actual drainage concentrations and transport times separately.

## Limitations

A zero-salt inflow is an extreme counterfactual. It is not a proposed operating choice or physically plausible concentration.

## Reproduction

The accompanying guide and scripts describe how to repeat the check against trusted cache inputs.

## Record history

- 2026-12-29 · Registered before inspecting the new numerical results.
- 2026-12-29 · Completed the six controls and eighteen independent source perturbations. Rebuilt scores on the original observational masks and archived the adverse comparisons.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/supply-origin-loading-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/supply-origin-loading-20261229.json)
