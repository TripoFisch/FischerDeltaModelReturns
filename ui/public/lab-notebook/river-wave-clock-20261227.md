# Do river pulses pass gauges and mouths at the correct time?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/river-wave-clock-20261227.html) · River budgets and transport · 2026-12-27 · completed

Corrected a timing error below the last river gauge. The controlled Feather pulse now takes 6.24 hours from Boyd’s Landing to the final cell instead of appearing there immediately.

## Question

Does the reach beyond the last gauge advance its hydrograph, and does a gauge between grid edges anchor the clock correctly at Gridley?

## Method

Replay the current and corrected routing kernels with analytic constant-speed ramps and isolated pulses, using real Feather gauge distances plus single-gauge, short, confluence and non-Bay reaches. Integrate travel from gauge positions to cell centres across segment boundaries. Hold water speeds, gauge values and shapes fixed. Compare local workstation and isolated Linux research runs.

## Measured

Check arrival in seconds, no early peaks below the last gauge, full pulse volume, consistency at internal gauge centres and tributary joins, unchanged constant fields and scenario travel times. Recheck matched historical Feather scores separately. Report any remaining mismatch between measurement and survey location.

## Results

Corrected a timing error below the last river gauge. The controlled Feather pulse now takes 6.24 hours from Boyd’s Landing to the final cell instead of appearing there immediately.

All 29 routed test geometries matched the analytic clock. The combined release and tributary pulse delivered the same 16,200 m³. The revised suite passed 202 tests twice on the research guest.

The imposed Gridley difference still gives 7.81 m³/s of error by day two. Changing travel time cannot remove a constant flow deficit.

## Physics

Integrate wave travel across true gauge boundaries, including parts of a cell, and time each tributary from its confluence.

## Prediction

This restores wave propagation in controlled cases. The historical forecast errors remain unchanged.

## Decision

Retain the shared clock locally for rivers, scenarios and ensemble coverage. No release or deployment.

## Limitations

Only the saved historical periods were used. The original hourly GRIC1 forecasts for the ten Gridley issues were unavailable. Revised observations may differ from those originally received.

## Reproduction

Use the attached field report for commands, revision, data requirements and cutoffs. Check the archived summaries offline. Full extraction requires the original files. Use the preserved historical snapshots for exact comparisons.

## Record history

- 2026-12-27 · Registered on December 27 before testing this question.
- 2026-12-27 · Results checked on 27 December UTC. Retain the shared clock locally for rivers, scenarios and ensemble coverage. No release or deployment.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/river-wave-clock-20261227.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/river-wave-clock-20261227.json)
