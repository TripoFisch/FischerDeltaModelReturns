# How far downstream does the mistaken freshwater input matter?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/freeport-salt-propagation-20261229.html) · Bay-Delta water pathways · 2026-12-29 · completed

Freeport inflow materially changes estuary salt, even where local geometry is unchanged.

## Question

Can a short-horizon inflow extension explain the late errors at gauges across the Bay, or does its influence stop upstream?

## Method

Keep the November 19 water state, gates, all other drivers, salinity sources and guarded analysis fixed through issue. Test inflow alternatives from the Freeport tail and ensemble studies, then rerun water and tracers on the original 332-hour case. Include a clearly marked diagnostic replacing only future freshwater flow with a centered gauge reconstruction. Compare the original observations and the independently restored verification panel, USGS tidal discharges, all eligible leads, time of first change and pre-issue identity. Do not present a perfect-forcing sensitivity as a forecast or as an achievable upper bound.

## Measured

Compare unchanged and perturbed runs on the same numerical law. Require identical pre-issue results, closed budgets, verified forcings, all registered flow and conductivity vetoes and improved regional error before broadening. No promotion from a single case or from a gauge-forced diagnostic. No DSM2 QUAL win count if there is no common issue.

## Results

The unedited replay was identical for 3,984 steps. Five late inflow changes held the first 2,882 steps fixed. For this launch the upstream pulse extension lowered the mean of 25 station conductivity errors from 655.79 to 632.59 µS/cm and mean flow error from 350.81 to 348.33 m³/s. No original conductivity veto occurred in this late treatment.

In a separate sensitivity using later measured inflow, the same average fell to 533.89 µS/cm. Twenty of 25 stations improved. Wins against holding remained 13. Roaring River dropped from about 1,921 to 1,074 and Mallard Island from 2,184 to 1,629 µS/cm. Rio Vista worsened about 26%. A restored station window worsened over 120%.

Starting the adjustments earlier could worsen overall error. The earlier-issue treatment reached 710.50 µS/cm with 50 vetoes. The latest case has 332 hours and no matched DSM2 comparison.

## Physics

A changed freshwater supply reaches the western marsh. Importing a better upstream measurement still cannot correct every local error.

## Prediction

The pulse benefit comes from one launch. The measured-flow result uses future information and is diagnostic only.

## Decision

Keep the operational inflow. Seek predictable upstream changes across seasons and verify routing before changing the boundary.

## Limitations

Use the existing six own-water development cases from August 19, September 3, October 3, October 18, November 2 at 08 UTC and November 19 at 12 UTC in 2026. Keep each original issue cutoff. The first five trace 336 hours and the last traces 332. For reconstruction, historical external forcing can contain information learned later. Do not touch protected cases. The physical control is the guarded initialization at 77abf861, with the same seven-day warm-up and the same 8 of 43 sites excluded from initialization. No competitor output may enter the solution. Cases are reused and their lead periods overlap. The observed times need not be the original delivery times. Site offset, depth, event-related gaps and instrument drift remain possible.

## Reproduction

Use the study guide and pinned inputs. Preserve the case clocks, station exclusions and earlier controls. Recreate intermediate arrays in separate private scratch.

## Record history

- 2026-12-29 · Registered the method and acceptance tests before looking at its results.
- 2026-12-29 · Recorded the results and the decision. No deployed settings changed.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/freeport-salt-propagation-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/freeport-salt-propagation-20261229.json)
