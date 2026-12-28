# Independent upper-river timing search: no eligible continuous event

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/20261204-upper-support-screen.html) · River budgets and transport · 2026-12-04 · completed

A separate Wilkins-selected search examined 228 daily origins while excluding all scored periods. None combined a new closed upstream pulse with complete boundary and target support. No upper candidate was scored and no upper travel-time success is claimed.

## Question

Can the retained observations supply an independent, continuous Wilkins-to-Verona pulse without selecting the event from downstream response?

## Method

Retrospective write-up of a follow-up plan declared after the six local-cohort scores but before any new upper-window prediction.

Use Wilkins values alone for pulse prominence, an interior maximum and half-excess recession within 14 days. Feather, Bear and Verona contribute only finite-support masks.

Require complete native 15-minute support from seven days before origin through two days after the score window.

Reject every score-window overlap with the six earlier windows, April or November. Enumerate all remaining daily origins and retain every rejection; do not relax rules or substitute a nonpulse control.

## Measured

Considered, excluded, supported and pulse-qualified origin counts.

Station-specific coverage for every candidate and source/code hashes.

Invariance to downstream amplitudes and correct handling of missing forcing and interval-boundary overlap.

## Results

Winter: 74 origins examined, 52 excluded for prior score overlap, 22 remaining, zero eligible closed pulses and zero fully supported remaining windows.

Warm season: 154 origins examined, 68 excluded, 86 remaining, eight pulse-qualified origins but zero fully supported windows. The eight origins overlap in two clusters, not eight independent events.

Every remaining winter window has a Feather/FSB gap. Every remaining warm window has a Verona gap, and 83 of 86 also have an FSB gap.

May 29–31 pulse windows have only 76.585% Verona support. June 17–21 pulse windows have 97.645–97.826% FSB and 99.728–99.955% Verona support.

The two selector regression tests passed in the final suite; independent review found no target-value leakage or coverage/exclusion defect. No upper model prediction was run.

## Physics

A missing boundary must remain unknown. Even a short gap can interrupt a coupled storage trajectory or obscure a filtered crest; counting a gapped window as complete would overstate validation.

## Prediction

The absence of an eligible test says nothing about whether the physical wave propagated or whether a model prediction was accurate. Upper travel time remains an open validation requirement.

## Decision

Keep the failed gate and all candidates. Diagnose provider and acquisition gaps, seek independent measured support, or evaluate explicitly bounded missing-forcing uncertainty in a separate experiment. Do not endlessly rerun or relax the same strict search.

## Limitations

The continuity requirement is deliberately strict and does not mean that the entire source records are unusable.

History and filter padding may overlap previously seen dates, while scored intervals may not.

No source substitution, target reconstruction or inferred missing flow was used to create a pass.

## Reproduction

Run upper_select.py with upper_plan.json and the immutable independent and independent-winter source directories.

The compact receipt retains all 228 candidates. Original selection SHA256 is 01561a307c43f739133bd70eafd159dcf52881c57d27658b9bd4f4754e7fc03d.

## Record history

- 2026-12-04 · Retrospective write-up of the completed support screen. The follow-up was declared after local-cohort results; no upper prediction or independent skill result is invented.
- 2026-12-05 · Reviewed explicit physics, prediction and decision badges during the publication audit. Removed automatic keyword inference, which could mistake negated gains or retention of a control for candidate success. Original measurements, result prose and evidence are unchanged.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/20261204-upper-support-screen.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/20261204-upper-support-screen.json)
