# Does the one-day temperature gain survive other issue times?

Registered December 27, 2026 UTC before this local test on the dedicated research guest and workstation. Control is Sturgeon 2.1.2 at `511623e1969e0cfd3aa880995c5d1310c82f4379` plus the earlier local watershed repairs, including the local station check, one-issue reader corrected pool accounting, signed wave travel and the complete mean hold. Source and input hashes accompany the results.

Is the apparent gain from anticipating the temperature cycle confined to forecasts starting before sunrise?

Use the previous six-inlet first-day comparison unchanged. Test the other three six-hourly UTC starts (18, 00, 06) each day inside the same archived window. The original 12 UTC score is the reference only.

Judge each clock on MAE and root mean of the mean squared errors against holding and the 25-hour mean. Inspect station MAE within and across clocks. Report incomplete clocks and adverse cases.

Use nov19-frozen section-inputs.npz with the identical seven-day fit, previous-only training cutoff, at least 75% of observed hours, latest within two hours and 24 complete target hours in the calendar. Score raw measurements equally inside each site-issue, then one vote per eligible site and issue. Require lower MAE and RMS on all new issue clocks than both baselines, at least four sites with eight dates at each clock, and no station losing more than five percent MAE to holding across new clocks for further research. Separate any one-clock station regression. This is a sensitivity study on overlapping revised historical measurements, not an independent release test. No other forecast verified.

No online edits, no change to issued predictions, no opening protected forward tests. Use existing published evidence and local copies only. Record failures and limits. Stop on a mismatch in source, units, timestamps or coverage. No production promotion from a diagnostic or a synthetic check.
