# Does a salt pulse return on the next spring and neap cycle?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/tide-window-echo-20261229.html) · Bay and coastal interfaces · 2026-12-29 · completed

A fifteen-day replay of salt pulses helped at Port Chicago and across the recent checks but increased the regional error on the older calendar checks.

## Question

Two weeks of simulated tides can miss skewed flood pulses. Can recent observations replay their shape better when lunar and solar tides nearly agree again?

## Method

About 29 lunar semidiurnal periods and 30 solar periods fit into 15 days. For each future quarter, subtract a centered 97-quarter mean from the measured value 360 hours earlier. Require the center and 80% local support. Exchange half the predicted short-period signal for this measured residual. Keep the forecast mean, clip to the earlier conductivity range of 1–60,000, and fall back to the existing estimate at a missing analog.

Compare full replacement, a 348-hour alternative one tide earlier, a deliberately reversed 366-hour lag and a local disagreement guard using the most recent 50 hours. Historical traces stay inside the 29-day prelaunch limit. Do not use any future measurements to estimate the phase.

## Measured

Use the prior dense eligibility and its weekly fallback, preserving measurement gaps. Compare against holding, the direct weekly tide and the fixed 25-hour smooth return to that tide after day five. Require at least 80% of measured quarters per band. Keep Port Chicago separate and count any loss over 5%. For each station and start compute RMS in µS/cm on identical measured clocks. Give station starts equal weight. Show days 1–5, week two, day 14 and total separately.

Retain only for future research if initial and full-window errors fall relative to the smooth return on both older and recent checks and the reversed control is worse. Require no worse than 5% extra error at Port Chicago.

## Results

For 213 recent station starts the two-week mean RMS fell from 402.88 to 398.97 µS/cm. Holding the last reading scored 576.92. At Port Chicago the error fell from 2,195.94 to 2,084.77 over five eligible starts.

Across 107 older starts error rose from 284.68 to 290.42. The agreement guard reduced that to 287.12 and scored 397.56 on recent dates. The 117 development cases improved from 206.95 to 203.04 with the half replay.

Recent full replacement scored 418.57. Replaying at 348 hours gave 461.24 and the reversed 366-hour control gave 502.54. Pulse shape alone did not travel reliably across seasons.

## Physics

One solar and lunar recurrence can preserve the shape of a tidal pulse. It cannot guarantee the same freshwater supply. The underlying model remains unchanged.

## Prediction

The unguarded replay fails the older calendar check.

## Decision

Reject an unconditional replay. Test the agreement guard alongside a separate timing estimate.

## Limitations

Use only the 43 CDEC sensor 100 positions and 13 clocks already opened in the salt-memory study. April and September 2017 and 2018 are development. April 2022 and April and September 2023 are the older calendar checks. The recent group covers August 19, September 3, October 3 and 18, November 2 and 19 of 2026. These are Delta and Bay gauges, not a survey of all California instruments. No other records, no 2022 late spring or September, no USGS profiles, no 2025, no gate tests, no downloads.

Check every history and earlier frozen forecast against the archived content digest. For the gauge calculation keep only values at or before issue, fixed UTC−8 for these CDEC clocks, then predict every quarter hour up to 336 hours or 332 on November 19. Agency arrival times and exact original revisions are unknown. Exclude observations after issue from predictors. All groups are exploratory. Do not tune on any new scores or promote from them.

## Reproduction

Follow reproduce.md to check the public results against the evidence tables. Individual historical traces require the archived inputs. The offline replay reproduced all 48 listed evidence files byte for byte.

## Record history

- 2026-12-29 · Registered the comparison, cutoff, scope, methods and decision rule before evaluating the alternatives.
- 2026-12-29 · Reject an unconditional replay. Test the agreement guard alongside a separate timing estimate.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/tide-window-echo-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/tide-window-echo-20261229.json)
