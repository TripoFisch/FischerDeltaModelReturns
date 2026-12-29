# What information was available before the forecast clock?

Can a later station reading change the forecast calculation, and how much coverage and skill survive earlier data cutoffs?

## Design

Inspect the exact publication and historical issue clocks, array digests, metadata and observation masks. Use a separate launch-only folder before predicting. Check the station estimator cannot open the stored observations during fitting. Compare launch fields and station-only predictions to a separate verification process that reconstitutes the historical controls. Test removal of all conductance measurements at and after the nominal launch by enforcing a strictly earlier quarter hour, and separate earlier cutoffs of six and 24 hours. Keep the nominal verification clock and original historical simulation fixed.

At each cutoff retain the available part of the prior week, re-evaluate fit eligibility with the earlier coverage and staleness rules, and calculate different controls for an exact final reading and last finite reading within three hours. Use the same held reference when there is a common station comparison. Never pad missing target samples. Include a control with an independent astronomical extrapolation learned only from the earlier observations and a held 25-hour mean. Verify that no hydraulic field is supplied to this controller.

Use the same earlier three development dates and the same three frozen transfer dates as the direct portability test. Close the forecast files before labels are joined. Measure all periods and adverse late changes. Distinguish hypothetical reporting delays from real provider revisions.

## Evidence and decision

Keep diagnostics on the original mask and on the mask with matched local fits, recent hold and observations. No station comparison may be called issue-time verified without a timestamped source receipt. A study passes the software boundary only with correct clocks, unchanged sealed predictions and a denied target read.

## Calendar and protection

Source 91c11d00f5442a68cefbb9db9ae2d5b19077a6e7. Development limited to the three openly studied 2026 launches October 3, October 18 and November 2. Transfer limited to three earlier authorized 2026 archives August 19, September 3 and November 19, each with only its prelaunch week and existing verification horizon. These are unused by this method, previously examined for other methods. No fitting to verification observations and no post-transfer selection. No access to protected campaigns including May, June or September 2022, 2023 profiles, gate tests, frozen competitor packages or new data. No network or deployment.

## Limits

Earlier issue simulations cannot prove data actually reached the operator in time. A known model trajectory across the verification period is permitted only in the explicitly conditional study.
