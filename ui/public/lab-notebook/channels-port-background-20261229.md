# Can we keep the computed tide and adjust only its slowly varying background?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/channels-port-background-20261229.html) · Bay-Delta water pathways · 2026-12-29 · completed

Keeping the modeled tide and letting a background correction fade over five days cut average conductivity error by 9.1%. It helped 181 of 233 station periods but increased error by over 5% in 15.

## Question

Replacing the tide with a fitted wave increased Port Chicago error. The three matched dates share a slowly varying shortfall. Keep the entire simulated tide instead.

## Method

Compute one shift from the mean of paired measured samples in the last 25 hours versus the first 25 simulated hours with the same within-cycle mask. Test a steady shift, a five-day decay and the common signed offset supported by all three previous 25-hour blocks allowing a 3% calibration margin. As a second independent check, compare the oldest two dates as a separate group from the other four. No fitting on verification data. Check a one-day reporting gap and ±3% history scaling. Runs with insufficient support revert to the original series.

## Measured

Use the same case, windows, original gauge, holding and matched DSM2 rules as channels-port-front. Preserve 24 or more readings per scored window. Count full, first and second week losses above 5%, day 14, station wins, the five better matched locations and the seven nominal locations. Require no extra weekly losses and both lower mean and median against the earlier reference for further consideration. Compare the previous ramp independently on common windows.

## Results

The fading shift reduced mean error from 433.93 to 394.49 µS/cm. The median period improved 7.95%. At Port Chicago the nominal mean fell from 2,458.06 to 2,133.78 with four of six starts better. The first two regional starts went from 385.36 to 328.14 and the remaining four from 461.31 to 431.90.

On the last day the mean fell from 434.73 to 426.83 µS/cm. Wins over holding rose from 113 to 120 of 218 on that day and from 96 to 113 of 231 over the whole run. In 47 of 464 weekly windows the estimate lost more than 5% against the unadjusted calculation.

The estimate beat DSM2 QUAL in 18 of 21 full comparisons, including all three at the nominal Port Chicago position. Mean errors were 731.91 versus 859.41 µS/cm. The five better matched locations gave 575.23 versus 616.17 with 12 of 15 wins. Through day five the nominal pair averaged 626.80 versus 860.91 with 18 of 21 wins.

The earlier gauge estimate gave 424.57 regionally and 828.30 in the 21 paired comparisons, winning all 21. The new shift reduced mean error but lost three of those wins. With a one-day reporting gap mean error was 400.37.

Using a steady offset common to three prior cycles gave the lowest regional mean of 380.16 and 127 wins over holding, but 34 large full-period regressions. An unchanging single-cycle offset gave 401.63 and 137 wins with 59 large regressions.

## Physics

The history at a gauge contains a background signal that lasts beyond one tide. Its persistence differs across the estuary. This calculation leaves every parcel and every salt flux unchanged.

## Prediction

The average improvement is strongest early. Holding the last reading still wins more often overall against the five-day decay. Corrected sensors include eight that were reserved during the initial water calculation.

## Decision

Keep the estimate in research. Check how much of the result survives without local observations at the eight reserved sites and with smaller offsets.

## Limitations

These are comparisons of a locally informed station estimate with historical simulations. No test of an issued forecast or independent transport skill follows from these counts.

Development follow-up chosen after inspecting the earlier scores. None of the dates is untouched. A station readout using prior local measurements cannot count as blind model skill or feed the transported water. Using a modeled future mean is possible only with the complete driver forecast and the historical run is a reconstruction.

## Reproduction

Use the study guide and pinned inputs. Preserve the case clocks, station exclusions and earlier controls. Recreate intermediate arrays in separate private scratch.

## Record history

- 2026-12-29 · Registered the method and acceptance tests before looking at its results.
- 2026-12-29 · Recorded the results and the decision. No deployed settings changed.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/channels-port-background-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/channels-port-background-20261229.json)
