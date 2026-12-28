# Why does the Feather lose flow below Thermalito?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/feather-release-routing-20261227.html) · River budgets and transport · 2026-12-27 · completed

Gridley lost to holding the last observation on every day of all ten complete starts. The river reader could combine hours from different forecast issues.

## Question

Can a fault in release, forecast joining, gauge placement or routing account for the persistent low forecast near Gridley?

## Method

Trace the Feather discharge path from source through the forecast transition and water balance to station and downstream output. Compare the retained configuration with a physically supported repair if a defect is found.

## Measured

Actual paired RMSE by lead at Gridley, Boyd’s Landing and Bend Bridge versus holding the last reading where retained. Check input availability, signed errors, water closure, clock and station identity. Use separate controlled process tests when full runs are absent.

## Results

Gridley lost to holding the last observation on every day of all ten complete starts. The river reader could combine hours from different forecast issues.

Day 14 flow error was 7.88 m³/s at Gridley against 0.92 holding steady. The corresponding comparisons were 12.42 against 12.32 at Boyd’s Landing and 55.62 against 58.38 at Bend Bridge.

The original reader filled a missing hour with an older 12 m³/s value and took a future 91 m³/s value at the tail. The repaired reader isolates one available issue. The Feather publication test excluded a 4,000 m³/s observation arriving one minute beyond the cutoff.

## Physics

Gridley’s forcing point is within 15 m of the mapped station. The check remains at cell 12. Using a consistent input cycle prevents spurious flow changes.

## Prediction

Historical errors are unchanged. The influence of the input defect on the ten starts is unresolved.

## Decision

Keep the single-issue reader, hourly gap checks, issue-specific provenance and observation cutoff locally. Do not infer an accuracy gain.

## Limitations

The original issue files for the ten Gridley starts are unavailable locally. These checks cannot establish a new forecast score.

The same five Windows publication tests fail before and after the changes. The Feather publication test passes. Recheck the platform-specific suite on Linux before deployment.

## Reproduction

Use the attached field report for commands, revision, data requirements and cutoffs. Check the archived summaries offline. Full extraction requires the original files. Later retrievals can differ.

## Record history

- 2026-12-27 · Registered on December 27 before testing this question.
- 2026-12-27 · Results checked on 27 December UTC. Keep the single-issue reader, hourly gap checks, issue-specific provenance and observation cutoff locally. Do not infer an accuracy gain.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/feather-release-routing-20261227.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/feather-release-routing-20261227.json)
