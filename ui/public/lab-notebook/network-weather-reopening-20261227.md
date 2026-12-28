# Can a barrier reopen safely in the simulation while its closing signal is active?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/network-weather-reopening-20261227.html) · Whole-system quality assessment · 2026-12-27 · completed

Waiting for the close signal to clear reduced rapid repeats from nine to six with routed water, but it increased the average duration error from 161.7 to 164.5 minutes.

## Question

Does requiring the close signal to clear reduce spurious repeat operations without degrading hydraulic duration at each inlet?

## Method

Compare four combinations of river inputs and control logic against the three dated operations in the Venice Lagoon Authority register. Hold the time step and all existing thresholds fixed.

## Measured

Absolute duration error, operation counts, short reopenings, changed timing, stage, flow, depth and salt, with the new rule confined to simulation.

## Results

Waiting for the close signal to clear reduced rapid repeats from nine to six with routed water, but it increased the average duration error from 161.7 to 164.5 minutes.

Without the new rivers, error fell from 168.5 to 164.7 minutes overall but grew at Lido and Malamocco.

On 22 December the model missed both the Malamocco and Chioggia operations under either rule.

## Physics

A clear closing signal removes one cause of immediate reversal. The thresholds alone do not explain actual barrier management.

## Prediction

Operation durations come from the Venice Lagoon Authority for 20–22 December. These warm-up events were already known when this diagnostic was registered.

## Decision

Reject the new reopening rule and keep Venice unchanged. Seek actual operating notices and independent observations on different dates.

## Limitations

Hydraulic duration is an estimate based on the authority's published correction. A single Lido duration covers both barrier arrays.

The pilot did not test an independent forecast.

## Reproduction

Use the attached field report for commands, revision, data requirements and cutoffs. Recompute derived results from the saved receipts. Original driver records stay outside the repository.

## Record history

- 2026-12-27 · 27 December 2026 UTC. Question and comparison registered before reviewing the new catchment driver results.
- 2026-12-27 · Results checked on 27 December UTC. Reject the new reopening rule and keep Venice unchanged. Seek actual operating notices and independent observations on different dates.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/network-weather-reopening-20261227.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/network-weather-reopening-20261227.json)
