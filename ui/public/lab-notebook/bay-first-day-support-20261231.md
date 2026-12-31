# Which instruments can test the morning forecasts by the next collection?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/bay-first-day-support-20261231.html) · Forecast verification · 2026-12-31 · completed

By 12:15 UTC on December 31 we had readings for 38 of 40 Delta sites but only 9 of 18 primary Bay water series. The four current meters had no usable profiles. These counts describe what we could check in the first few hours.

## Question

Where can the scheduled half-day observation collection verify an unchanged issue, and where are we still waiting for a usable measurement?

## Method

Use only the existing forecast-specific validation scripts for the December 31 Bay water study, thermal renewal, successive issues, current-meter pair, wind, pump, Banks and Delta station holdouts. Compare the first detached observation monitor at 07:15 UTC and the scheduled 12:15 UTC monitor. Verify each database digest and keep capture times separate. For pump, Delta and wind use the previously registered direct collection near 07:30 and after 12:15. For the current-meter pair use only the earlier dry check and the four noon profiles. Preserve the original radar capture with its original eligibility cutoff. Do not request a new radar vintage.

Run the existing validation against the elapsed portion of each study only. Keep all observation and forecast archives private. Record summary support by study, station and variable, keeping exact and nearest matches separate where the original study distinguishes them. Split the wind quantities, separate model variants from measurement counts, and never pool repeated gauge readings as independent measurements. In particular a second model segment at one pump is a sensitivity test. Missing comparisons count as gaps. Report clock, coverage and report hashes without raw series.

Require each reported subset to obey its own timing and coverage checks. If a report lacks support, preserve the gaps or failure. A reading may arrive late or carry an approval flag. Do not infer an instrument fault from absence or claim a forecast improvement from these first few hours. Keep the next full comparisons pending. Exclude the later launch and the separate protected noon pressure trial entirely.

## Measured

Elapsed targets, usable samples by instrument and study, earlier versus later reports and whether an independent window has closed.

## Results

The number of Delta sites with matched readings rose from 15 to 38. All 22 transfer sites had a match by the second collection. Those sites are a subset of the 40.

The Bay water test had two exact readings per supported series. Three of nine temperature renewal sites had at least one reading. The comparison of successive issues had a single match at each of 29 of 46 points.

Two of four pump stations had measurements. Banks supplied six and Jones supplied four for each variable. Multiple forecasts at one instrument reuse its observations.

Each of two wind buoys had five of six hours. The changed part of the wind forecast starts January 2. No current profiles were available. The earlier radar check also had no match.

No series lost pairs between the two checks. Only the early observations were available. Delayed and missing reports remain possible.

## Physics

One report at one depth can miss a tide reversal. Different reporting clocks and measurements shared by several model cells also limit what we can infer about transport.

## Prediction

Measure the change in early coverage without ranking the trial forecasts.

## Decision

Keep the original forecast times and wait for the remaining observations. Count each gauge once when assessing station coverage. Check gaps against later deliveries before drawing conclusions about the instruments.

## Limitations

Observation cutoffs and target spacing vary by study. Counts overlap between studies and cannot be summed to obtain a watershed score.

The first hours of a single winter launch do not resolve long-run quality. Missing or revised data can change apparent coverage.

## Reproduction

Use the two original detached monitor snapshots and the archived verification reports. Follow the instructions in README.md to check their clocks and rebuild both tables.

## Record history

- 2026-12-31 · Recorded the comparison, prior inputs and decision criteria before evaluating outcomes.
- 2026-12-31 · Keep the original forecast times and wait for the remaining observations. Count each gauge once when assessing station coverage. Check gaps against later deliveries before drawing conclusions about the instruments.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/bay-first-day-support-20261231.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/bay-first-day-support-20261231.json)
