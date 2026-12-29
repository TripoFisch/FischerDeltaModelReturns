# Do paired error estimates survive another set of instruments?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/sweep-trial-odds-20261229.html) · Bay-Delta water pathways · 2026-12-29 · completed

The paired probabilities beat local frequency in 10 of 14 deployments. The nominal 90% velocity ranges covered only 71.5% at Rosario Strait.

## Question

Are the earlier probability improvements still visible across new surveys, including when individual sites have few opposing flows?

## Method

Use the signed spin forecast and its prelaunch week of paired error profiles. Compare three-way probabilities with earlier local rates, direct signs, no opposition, independent marginal errors and reflected errors. Preserve 90% speed ranges and measure their actual coverage and width.

## Measured

At 2 cm/s require a lower average probability error than local rates and direct signs in both groups, no site loss above 5% against local rates, and at least 80% coverage per station. Assess alerts separately with no lost hits or added false calls. Retain day 14, days 1–5, each station and 1 and 4 cm/s.

## Results

At 2 cm/s signed probability error fell from 0.044132 for historical rates to 0.031705 in the Bay. Direct spin scored 0.042583 and independent errors 0.034211. Elsewhere the corresponding scores were 0.068096, 0.058784, 0.069673 and 0.066787. Smaller scores are better.

Mean interval coverage was 83.95% at a mean width of 0.178 m/s in the Bay and 86.86% at 0.456 m/s elsewhere. Coverage fell below 80% at Dumbarton Bridge, Redwood Point and Rosario Strait. Redwood Point probability error rose 15.3% against history. At the southeast end of Alameda Estuary both errors were near zero and the relative loss exceeded 100%.

The most likely outcome found 110 of 638 Bay events with 32 false calls and three of 708 elsewhere with five false calls. Direct spin found 184 and 125. At 2 cm/s both groups beat local rates for days 1–5 and day 14. At 4 cm/s on the final day the Bay score worsened from 0.012282 to 0.015447.

## Physics

The layers can share a common speed error. Independent errors lose that information, but the size of the paired errors can change from one week to the next.

## Prediction

The lower aggregate probability error did not ensure usable warnings or adequate intervals at each instrument.

## Decision

Keep probabilities and actual coverage visible. Reject the intervals and most-likely class as an operational warning method.

## Limitations

Use the NOAA CO-OPS historical current survey catalogue already archived by projected-tide. Exclude all stations used in the 39-deployment comparison and every station with earlier profiles in current-transfer, projected-tide, turn-transfer and paired-survey. Select in ascending ID order. Check up to eight sufficiently long deployments each for SFB12, SFB13, PUG17, CLR22, CAB14 and NYH19, seeking four eligible per Bay campaign and two per other campaign. Apply the 43-day catalogue, 42-day data, six-minute cadence, upward-looking direction, flood-axis and 6–60 quality-bin tests in paired-survey. Use only the 28-day history before each launch and known tidal clocks. Require 80% of both the first 21 and the final seven training days for each view, and 80% of the verification period. Skip unsupported cases. Freeze predictions for all 20,160 future minutes and copy the seal digest off the compute host before requesting the two target weeks. Use the actual minute of each observation. Preserve gaps, exclusions and revised archival status. Survey dates can overlap earlier campaigns. These are new instrument locations within this comparison and retrospective launches. Operational receipt delays are unknown. No measured velocity result establishes flow across the entire channel, fishing success, a salinity forecast or a head-to-head with DSM2. Leave earlier USGS and laboratory reservations closed.

## Reproduction

Use the study guide and pinned inputs. Preserve the case clocks, station exclusions and earlier controls. Recreate intermediate arrays in separate private scratch.

## Record history

- 2026-12-29 · Registered the method and acceptance tests before looking at its results.
- 2026-12-29 · Recorded the results and the decision. No deployed settings changed.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/sweep-trial-odds-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/sweep-trial-odds-20261229.json)
