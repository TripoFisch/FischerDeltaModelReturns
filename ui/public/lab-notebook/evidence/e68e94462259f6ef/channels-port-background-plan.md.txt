# Can we keep the computed tide and adjust only its slowly varying background?

Registered December 29, 2026 UTC before evaluation.

Replacing the tide with a fitted wave increased Port Chicago error. The three matched dates share a slowly varying shortfall. Keep the entire simulated tide instead.

Compute one shift from the mean of paired measured samples in the last 25 hours versus the first 25 simulated hours with the same within-cycle mask. Test a steady shift, a five-day decay and the common signed offset supported by all three previous 25-hour blocks allowing a 3% calibration margin. As a second independent check, compare the oldest two dates as a separate group from the other four. No fitting on verification data. Check a one-day reporting gap and ±3% history scaling. Runs with insufficient support revert to the original series.

Use the same case, windows, original gauge, holding and matched DSM2 rules as channels-port-front. Preserve 24 or more readings per scored window. Count full, first and second week losses above 5%, day 14, station wins, the five better matched locations and the seven nominal locations. Require no extra weekly losses and both lower mean and median against the earlier reference for further consideration. Compare the previous ramp independently on common windows.

Development follow-up chosen after inspecting the earlier scores. None of the dates is untouched. A station readout using prior local measurements cannot count as blind model skill or feed the transported water. Using a modeled future mean is possible only with the complete driver forecast and the historical run is a reconstruction.
