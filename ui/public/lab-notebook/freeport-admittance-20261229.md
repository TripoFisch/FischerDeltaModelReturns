# Can the water surface take up the missing tidal momentum?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/freeport-admittance-20261229.html) · Bay-Delta water pathways · 2026-12-29 · completed

Letting channels store water sharply reduced the artificial current in Dead Horse Cut.

## Question

Routing a phase difference through closed loops forces impossible currents and fails neighboring gauges. What if a small level change in channels carries part of that wave?

## Method

Build a passive linearized shallow-water network on open reaches with two half-channel fluxes and one mobile volume per reach. Match the preceding tidal day area, width and Manning linearization. Hold external stage and outside inflows fixed, gates and pools fixed. Decompose the 72-hour discharge response into tidal harmonics. Infer the pressure and level change required to impose those harmonics simultaneously or leave each station out. Repeat with all channel storage shut off as a limiting check. Check separate low- and high-frequency constituents, condition and closure. Include the effect on channel 333.

## Measured

Include zero forcing and sealed box checks. Keep the same four gauges, pre-issue cutoffs and exclusions, include the original prior in every comparison. No extra water or imposed future observations. Close volume to at most 1e-6 of gross flux and keep finite free-surface changes smaller than the measured tidal range and response current below the earlier screen at every channel. Compare site, date, week, day 14, derivative timing, omitted station and peak demand. Strictly diagnostic before any transport replay. No deployment.

## Results

On identical two-frequency forcing the largest summed velocity amplitude at 333 dropped from 1.357 to 0.307 m/s. The largest network increment fell from 1.648 to 0.882 m/s. The mobile response required up to 0.420 m of stage change.

Full-constraint discharge error averaged 175.10 against 265.82 m³/s. The single tidal term gave 189.40. With the tested meter omitted the two-term version scored 266.39, with eight losses over 5%. Both transfer and support still fail.

## Physics

The ordinary channels can exchange water with their local surfaces instead of balancing everything through distant loops. Harmonic continuity includes the fixed-height boundary flux.

## Prediction

The gains at fitted sites do not establish a salt or regional prediction benefit.

## Decision

Keep the mobile-volume calculation as a diagnostic and reject the forced phase correction.

## Limitations

The amplitudes bound the sum of two constituents. The correction is imposed on a historical simulation. Its harmonic pressure balance is separate from verification of any nonlinear hydraulic trajectory.

Use the existing six own-water development cases from August 19, September 3, October 3, October 18, November 2 at 08 UTC and November 19 at 12 UTC in 2026. Keep each original issue cutoff. The first five trace 336 hours and the last traces 332. For reconstruction, historical external forcing can contain information learned later. Do not touch protected cases. The physical control is the guarded initialization at 77abf861, with the same seven-day warm-up and the same 8 of 43 sites excluded from initialization. No competitor output may enter the solution. Cases are reused and their lead periods overlap. The observed times need not be the original delivery times. Site offset, depth, event-related gaps and instrument drift remain possible.

## Reproduction

Use the study guide and pinned inputs. Preserve the case clocks, station exclusions and earlier controls. Recreate intermediate arrays in separate private scratch.

## Record history

- 2026-12-29 · Registered the method and acceptance tests before looking at its results.
- 2026-12-29 · Recorded the results and the decision. No deployed settings changed.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/freeport-admittance-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/freeport-admittance-20261229.json)
