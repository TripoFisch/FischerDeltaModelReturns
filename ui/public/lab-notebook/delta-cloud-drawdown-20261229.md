# Does contracting the side volume as stage falls remove the exposed-pocket failure?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/delta-cloud-drawdown-20261229.html) · Bay-Delta water pathways · 2026-12-29 · completed

Letting the pocket drain conserved the local water inventory but made the regional forecast worse.

## Question

Two channel stores exceed all available water partway through November 2. A permanently wet storage assumption is invalid there.

## Method

Do not repair the failed runs. Preserve the exact invalid case, clock, minimum, altered volume and branch. Score the original fixed pockets only where they are feasible. Keep a separate common mask and unchanged water. Test a new geometric rule whose occupied volume is a prelaunch scale times the wetted share, receding in proportion to present total water volume. Drain at the old pocket concentration and refill from the mobile concentration. Preserve water and salt on every event.

## Measured

Use the existing six-case screen. Require finite nonnegative salt and relative transport residual under 1e-6. At least 24 matched readings per station and window. No loss above 5% in any of seven conductivity windows. Do not reduce wins over holding the last value overall or among excluded gauges. Average and median relative RMSE must not worsen overall or in week two. Check DSM2 QUAL on the three common dates at the seven nominal locations and five better matched ones, full duration and first five days. Do not recommend a physical change at the expense of any full-period win count. No hydraulic changes allowed in a salt-only trial. Follow favorable comparisons with an independent check and stress on starting data. No automatic live activation. The 17 recovered November sites and both mapped locations of two extra marsh sites are additional vetoes. Report any entry exceeding 5%.

## Results

The moving-volume version completed all six runs at 512.96 versus 433.93 µS/cm. It beat holding 74 times compared with 96 and lost every one of the 15 closer DSM2 comparisons.

The worst full-interval increase was about 570 µS/cm at Antioch on Nov 2. The no-pocket version recovered original and western arrays exactly.

## Physics

Proportional draining fixes the negative-water defect. It does not make the proposed bank volume correct.

## Prediction

Good mass accounting alone cannot independently validate residence time.

## Decision

Reject this storage rule. Retain the dry-state regression check.

## Limitations

Repeated development replays with historical forcing. DSM2 QUAL covers only three shared dates. Five better aligned locations and a wider set of seven are shown separately. The two additional marsh gauges carry no direct DSM2 result here. Public forecast skill remains untested.

Repeated development replays with historical forcing. DSM2 QUAL covers only three shared dates. Five better aligned locations and a wider set of seven are shown separately. The two additional marsh gauges carry no direct DSM2 result here. Public forecast skill remains untested. September 18 has already been used by earlier experiments. It is disjoint from the main six, with no matched DSM2 comparison supplied here.

## Reproduction

Use the study guide and pinned inputs. Preserve the case clocks, station exclusions and earlier controls. Recreate intermediate arrays in separate private scratch.

## Record history

- 2026-12-29 · Registered the method and acceptance tests before looking at its results.
- 2026-12-29 · Recorded the results and the decision. No deployed settings changed.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/delta-cloud-drawdown-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/delta-cloud-drawdown-20261229.json)
