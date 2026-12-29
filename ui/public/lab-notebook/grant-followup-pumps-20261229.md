# Can daily exports explain more of the measured flow?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/grant-followup-pumps-20261229.html) · Grant Line Canal operations and flow direction · 2026-12-29 · completed

The daily forebay series did not improve on daily pumping in July 2024.

## Question

If Clifton Court draws directly on this tidal reach, daily forebay intake should explain more than pumping alone.

## Method

Use the public Reclamation daily coordinated operations report for July 2024, with the state Delta pumping column and Clifton Court column kept separate. Compare the USGS Grant Line daily mean and fraction of signed volume that is negative with a held training mean, fitted state pumping, fitted forebay intake and the two terms combined. First 14 days for estimation, final 14 days for comparison. Use full July on the fixed Pacific standard clock with a civil-clock sensitivity and ±one day alignment sensitivity. Use a prior-day-only alternative. Show control sites separately. This historical supply correction is unavailable at forecast issue.

## Measured

Require at least ten usable days in each segment, at least 90% of the quarter hours per daily measure, lower errors on both outcomes than the constant and pump-only estimates under both clocks and positive correlation between intake and net flow. Require a second independent month for transfer. Keep daily records separate from hourly operation times and never infer a gate movement from daily accounting alone.

## Results

On the final 14 days the fixed mean, state pumping, forebay and combined regressions gave 16.153, 16.136, 16.152 and 16.112 m³/s error. Errors in negative volume share were 6.59, 6.54, 6.57 and 6.49 percentage points.

Changing to the local summer clock changed the concurrent forebay correlation from 0.013 to 0.426. The forebay fit still lost to pumping. A previous-day intake fit gave 15.603 m³/s against 15.537 for previous-day pumping. The next-day test also lost and deliberately used hindsight.

## Physics

The forebay stores water between intake and pumping. A daily accounting value cannot recover the sequence of opening heights.

## Prediction

Daily operating records were published later and did not win the reconstruction test.

## Decision

Do not substitute daily intake for local gate settings.

## Limitations

The previous Grant Line Canal trial on channel 213 missed 210 of 515 observed reversals. Keep every original signed turn. No production changes, no 2025 or protected periods, no new gauge requests by this study. Use prior public agency documents and existing local archived discharge only. Public references are checked at study time for provenance. Historical dates of actual operations cannot drive a forecast unless the instruction was recorded before issue.

The source time may precede the original delivery time. Revisions and incomplete observations limit interpretation. Exact gate records were unavailable. These are archived diagnostics with no date-matched issued competitor.

## Reproduction

See reproduce.md and the source hashes. The numerical checks used preserved USGS responses. Run report.py on the saved tables for the monthly contrasts.

## Record history

- 2026-12-29 · Registered the question and criteria before inspecting the new results.
- 2026-12-29 · Recorded the historical evidence, comparisons and decision. No production setting changed.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/grant-followup-pumps-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/grant-followup-pumps-20261229.json)
