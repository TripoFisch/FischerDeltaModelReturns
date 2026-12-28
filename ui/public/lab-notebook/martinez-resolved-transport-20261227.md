# Does the spring and neap signal improve inland conductivity?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/martinez-resolved-transport-20261227.html) · Delta salinity · 2026-12-27 · completed

Four tidal frequencies cut Martinez RMS error from 4,166 to 1,965 µS/cm. Inland daily error rose from 747.5 to 884.8.

## Question

Can the more accurate four-constituent boundary model improve the salt forecast at withheld stations?

## Method

Use the fixed 28-day M2, S2, K1 and O1 model of martinez-spring-neap and its fixed 25-hour recent mean. Hold instantaneous values on the five-minute clock. Replace only the future incoming conductivity at node 361. No refitting using inland results.

## Measured

Score the same 306 measured coastal hours, and every one of 58 withheld station-days against original, free, initialized, last reading and two-constituent estimates. Report daily MAE, 1–2, 3–5, 6–10, 11–14 and final partial day, individual sites and budgets. Require lower coastal RMSE, lower overall inland MAE and no lead or station MAE loss over five percent for further study as a forecast. Require salt residual below one ppm, unchanged control water and analysis. No matched agency predictions assumed. One sparse event cannot justify operational rollout.

## Results

Four tidal frequencies cut Martinez RMS error from 4,166 to 1,965 µS/cm. Inland daily error rose from 747.5 to 884.8.

Port Chicago error rose 92%. Less salt entered with the incoming water, despite almost no change to the mean over time.

## Physics

The modeled flux depends on which concentrations coincide with incoming water. The transport ledger confirmed the change.

## Prediction

The gauge result passed but the withheld inland sites failed.

## Decision

Reject the direct boundary replacement.

## Limitations

One sparse event with revised inputs and a partial last day. The longer fit also used a different observation history.

## Reproduction

Use the attached field report for commands, revision, data requirements and cutoffs. Check the archived summaries offline. Full extraction requires the original files. Use the preserved historical snapshots for exact comparisons.

## Record history

- 2026-12-27 · Registered on December 27 before testing this question.
- 2026-12-27 · Results checked on 27 December UTC. Reject the direct boundary replacement.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/martinez-resolved-transport-20261227.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/martinez-resolved-transport-20261227.json)
