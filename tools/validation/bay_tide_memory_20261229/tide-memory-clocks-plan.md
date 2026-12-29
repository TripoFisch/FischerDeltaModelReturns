# Can earlier gauge histories support a fair test of forecast memory?

How much of a month of historical conductivity was actually available before each of the thirteen launches?

## Procedure

Recover seven CDEC launch snapshots with exactly nine previously recorded station groups each. Check original archive and individual identities before parsing, including units, source, timestamps and station order. Keep positive unflagged readings on quarter hours. Use the same fixed eight-hour shift from source labels to UTC. Never impute targets. Reconstruct at most 29 days of prelaunch history and the following fourteen days, with issue included only on the input side.

Recover the earlier six 2026 histories with their receipt digests. Restrict each to its documented seven preceding days and matching quarter-hour targets. Combine earlier observations only where their recorded times precede the new issue or equal it. Where archives overlap, prefer the nearest available vintage, preserve any discrepancies and test preferring the earlier vintage. Never fill a missing reading from future timestamps. Mark calendar gaps and inspect supported history length.

Write physically separate forecast inputs and targets, use a read guard during prediction, sign every forecast array and check every target clock before scoring. Require strict support of 90% of the last seven days and 90 of the last 100 quarters, a last report within the final twelve quarters and a usable preceding week with 126 distinct hours, nonconstant training, a last sample within three hours and full rank. Require 80% measured targets within each time band. Keep a wider diagnostic of support with at least 24 readings and an hourly alternative.

## Evidence and decision

Require every source identity and control check to pass or mark the affected comparison unavailable. For historical CDEC controls use the same sites and dates and compare sample counts and errors with complete historical rows. Keep gaps, disagreement, timing uncertainty, calibration windows and actual coverage explicit.

Each case is one station at one launch. Evaluate mean of case RMS errors in µS/cm, the number of smaller errors and losses over 5%, with matched holding. Disaggregate by calendar and retain unsupported comparisons. No selection or retuning from the transfer outcomes. No change to the published product.

## Limits and scope

Recovering a reading with a timestamp at or before launch does not prove an operator had that version by launch. These are controlled historical tests.

Use revision 51a9632a2dc45e39ad95508689fe977878f4652a. Use previously open CDEC sensor 100 station snapshots for the April 1 and September 1 launches in 2017 and 2018 as development cases. Hold the method fixed for the April 1, 2022, April 1, 2023 and September 1, 2023 CDEC launches. Earlier studies used those dates for other forecasts. The six previously examined 2026 cases are August 19, September 3, October 3, October 18, November 2 and November 19. No late spring or September 2022 cases, USGS archives, profiles, other gate or salt trials, 2025 data or new network requests. Run offline. Preserve all archives.
