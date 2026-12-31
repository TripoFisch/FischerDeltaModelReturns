# Retest with previously sealed input snapshots

The original test could not recover earlier China Camp input receipts. For the same three methods and gates below, recover one complete instrument history from the latest published baseline snapshot strictly before the new forecast cycle. Verify the SHA-256 digest, capture, receipt, publication and reading times. Select the most recent day-one prediction per instrument reading from earlier public issues using only that sealed history. Do not use the later verification readings for input availability or past error reconstruction. Include earlier published issues beyond the scoring window as history only. Report support, temperature and screen trade-offs. Keep previous scores in the notebook.

# Is the near-shore temperature error predictable before issue?

Recover the most recent previous issue per station and observed time, restricted to day-one forecasts whose targets and matching readings precede the new cycle. Require the archived observation receipt by that cycle, with the same value. Evaluate only the mature issues as defined by the published scorecard in the 30 days ending 31 December at 00 UTC. Lock three estimators and one common support rule now.

* Mean error over 25 hours, fading over the next 25 hours. This tests short thermal memory.
* Median error over seven days carried forward. This tests a persistent difference between station and cell.
* Fit a mean with 24-hour and 12.4206-hour sine/cosine terms to seven days of errors and extend it through the horizon. Test repeatable daily heating and tidal exchange without importing later forecasts.

Require at least four distinct recent readings and at least 48 distinct prior readings spanning four days, with a full-rank design and condition number under 10. Keep the issued value where unavailable. Score China Camp first for temperature RMSE and both crossing errors, then all Bay and upstream stations and each forecast day for transfer. Report raw and common-support scores and changes by issue. Keep this study diagnostic. A candidate must lower both crossing errors at China Camp without worsening its temperature RMSE, area RMSE or day 14 RMSE before testing on independent conditions. Never use predicted fish presence as a target.
