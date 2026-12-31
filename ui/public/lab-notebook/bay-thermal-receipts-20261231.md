# Can sealed histories recover the missing China Camp temperature test?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/bay-thermal-receipts-20261231.html) · Forecast verification · 2026-12-31 · completed

Sealed observations restored 17 usable China Camp issues. The best temperature correction reduced RMSE but more than doubled the number of missed thermal windows.

## Question

What changes when the pre-issue errors come only from already published station histories?

## Method

The original test could not recover earlier China Camp input receipts. For the same three methods and gates below, recover one complete instrument history from the latest published baseline snapshot strictly before the new forecast cycle. Verify the SHA-256 digest, capture, receipt, publication and reading times. Select the most recent day-one prediction per instrument reading from earlier public issues using only that sealed history. Do not use the later verification readings for input availability or past error reconstruction. Include earlier published issues beyond the scoring window as history only. Report support, temperature and screen trade-offs. Keep previous scores in the notebook.

Recover the most recent previous issue per station and observed time, restricted to day-one forecasts whose targets and matching readings precede the new cycle. Require the archived observation receipt by that cycle, with the same value. Evaluate only the mature issues as defined by the published scorecard in the 30 days ending 31 December at 00 UTC. Lock three estimators and one common support rule now.

* Mean error over 25 hours, fading over the next 25 hours. This tests short thermal memory.
* Median error over seven days carried forward. This tests a persistent difference between station and cell.
* Fit a mean with 24-hour and 12.4206-hour sine/cosine terms to seven days of errors and extend it through the horizon. Test repeatable daily heating and tidal exchange without importing later forecasts.

Require at least four distinct recent readings and at least 48 distinct prior readings spanning four days, with a full-rank design and condition number under 10. Keep the issued value where unavailable. Score China Camp first for temperature RMSE and both crossing errors, then all Bay and upstream stations and each forecast day for transfer. Report raw and common-support scores and changes by issue. Keep this study diagnostic. A candidate must lower both crossing errors at China Camp without worsening its temperature RMSE, area RMSE or day 14 RMSE before testing on independent conditions. Never use predicted fish presence as a target.

## Measured

Temperature RMSE, misses and extra windows between 11.9 and 21.9 °C, common support, lead day and site.

## Results

Archived histories expanded the common test from 10,897 to 23,140 pairs at 15 of 16 stations. All original temperatures and baseline station scores remained unchanged.

At China Camp, 1,608 matched pairs across 17 issues improved from 1.592 °C RMSE to 1.492 with fading memory, 1.336 with a weekly offset and 1.537 with the daily and tidal fit.

The offset reduced extra windows from 622 to 339 but raised misses from 111 to 249. Fading memory raised misses to 141, and the periodic fit raised them to 293. Every trial failed the joint requirement.

Over all stations with usable histories, temperature error fell from 0.726 to 0.696, 0.663 and 0.681 °C respectively. Fading improved 13 of 15 stations. The offset helped only nine and worsened both upstream areas.

Including uncorrected pairs where needed, weekly offsets cut pooled RMSE from 0.798 to 0.763 °C and day 14 from 1.089 to 1.066. Day 14 thermal misses rose from seven to fifteen.

## Physics

The persistent offset reduces error at the shallow station but cannot recover when its measured water crosses the temperature boundary. It is not sufficient evidence of the cause.

## Prediction

The smallest temperature error was a poor guide to the missed water windows. No correction met the full requirements.

## Decision

Retain the sealed-history method for subsequent trials. Reject all three forecast changes. Separate shallow-water heat exchange from regional temperature errors in the next study.

## Limitations

December issues overlap. A fitted temperature error is not a hydraulic mechanism or evidence of animal presence.

## Reproduction

Run python tools/validation/bay_thermal_receipts_20261231/sealed.py STORE OUTPUT.json with the frozen December store. The input checks use the original ledger history bytes, timestamps and SHA-256 digest. Run pytest on test_sealed.py.

## Record history

- 2026-12-31 · Recorded a revised history source before rerunning the unchanged correction rules.
- 2026-12-31 · Recovered additional support through past publications. Rejected all three changes despite lower temperature RMSE.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/bay-thermal-receipts-20261231.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/bay-thermal-receipts-20261231.json)
