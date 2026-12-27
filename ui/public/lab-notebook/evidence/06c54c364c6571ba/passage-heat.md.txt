# Do recent river temperatures help predict passage?

Use [the frozen calendar and seven-count trial](protocol.md) and the
[April–May follow-up](spring.md). This is an exploratory test on the
same years. Keep fall and April–May separate. Both periods have been
used to inspect the original count methods. No unseen validation claim.

For each eligible issue take the seven project water temperatures
(TempC) and adult Chinook counts ending three days before day 1. Retain
the same ten preceding years of complete counts as that issue's controls.
Compare the recent seven-day mean temperature with each prior year's on
the same dates. Give that year's counts weight exp(−0.5 × (difference in
°C / 1.5)²). Use equal weights if fewer than eight histories have seven
finite values between 0 and 35 °C, if the current seven measurements are
unavailable, or if the effective weighted sample is below four.
Normalize and average the resulting calendar with the unweighted
calendar in equal parts. Apply the exact same seven-day smoothing,
weekly count adjustment and 14-day decay used in the first experiment
to both versions. Report fallback frequency. Never use a projected or
observed future temperature or this year's run total.

Use the frozen group and day rules for the count experiment. Require
at least 80% supported starts, lower mean yearly RMSE by at least 5%
against the original recent-count candidate, plain calendar and last
count on both days 1–3 and 8–14, and no loss over 5% at any lead
against the original recent-count candidate in both periods and runs.
Report paired errors, date splits and unfavourable results. Advance
only to prospective work. Keep failed hypotheses visible. Absence of
competing issued forecasts receives no credit.
