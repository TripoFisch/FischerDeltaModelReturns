# Six openings between the Bay and Delta

The archived network carries tidal water through three paths that the existing handoff can omit. The [earlier aerial and geometry investigation](../bay_berms_20261229/README.md) identified the paths. This study asks whether water discharge and a little parcel of material would cross the right opening, at the right time, if those connections were restored.

**Verdict.** The physical route is feasible in these controls. The existing hourly and five-minute sampling assumptions both matter, and the first backward move can start too early. The attached [two-file timing patch](entry-time.patch.txt) only changes that last behavior in a disposable test build. We made no release changes. No field accuracy, fish movement, salinity or forecast improvement follows from these results alone.

## What we tested

The [interface inventory](interfaces.json) uses 603 Sturgeon states at fifteen-minute intervals from 20 December 2026 16:00 UTC through 26 December 22:30 UTC. The [window plan](passage-window-plan.md) records two stopped import attempts. We excluded 1,413 rows beyond the history cutoff. The native model outputs describe forcing. They supply no independent truth about flow at either bank.

| DWR branch | Represented hydraulic length, original grid | Absolute storage discrepancy / endpoint throughput |
|---|---:|---:|
| 442 | 2,918 m | 0.212% |
| 464 | 379 m | 0.386% |
| 528 | 341 m | 0.0098% |

Only the part assigned to the network between wet interfaces was retained. That is 100% of channel 442, 10.62% of 464 and 91.65% of 528 on the original grid. For partial reaches the flow at each interface is interpolated from the two modeled endpoint values. The underlying reach provides a single section area. This budget cannot independently establish local bed volume or real tidal storage.

We retained all 25 earlier crossings. Six new contacts reached wet triangles on each of the three tested grids. Each branch carried reversing discharge and had full hydraulic input coverage. The residual compares area times length with integrated endpoint flow over each interval. Cancellations can hide a net water imbalance, so we also retained signed cumulative volumes.

## A section can pass while its current points the wrong way

[The original correction](normal.json) met every discharge tolerance on the opening test with still Bay water. Across the first 25 hourly states it gave a local current in the opposite direction at 23 of 150 original-grid release points. Opposing current can be physical at an actual bank. This controlled test asks whether the correction **itself** introduces it.

| Method | What happened |
|---|---|
| [Constrain neighboring velocities](pin.json) | Local current improved. Some variants changed old boundary flows or introduced extreme internal volume imbalances. No common configuration passed. |
| [Rotate a quadratic streamfunction](stream.json) | Zero added velocity divergence still left a depth-weighted discrepancy up to 25 m³/s. An alternative whole-grid transport representation could not be inserted unchanged on only one triangle. |
| [Use two new edge points](split.json) | The only common development pass required 1% endpoint strips and a triangle angle as low as 0.204°. It subsequently failed at slack water. |
| [Use a cubic correction of depth transport](depth.json) | The correction redistributes flow along a face and makes up just the measured difference between the integral of depth times speed and the product of their means. A separate mean term changes local divergence by this accounted amount. Earlier neighboring flows were preserved. Keeping the old integral instead missed the imposed section targets. |

The [next 126 hourly samples](transfer.json) were reserved for the profile test. Their underlying branch flows had already been examined. At the original-grid entry, wrong signs fell from 112 of 756 to one. Above one tenth of each opening’s own initial maximum the count fell from 88 of 689 to zero. Both alternate layouts went from 98 to one overall. Single-precision coefficients on the original layout still missed a local closure limit of 0.0001 m³/s, reaching 0.000152 m³/s.

At the last failure on 464 the imposed discharge magnitude was just 0.000615 m³/s. [Limiting the initial setback](entry.json) to the distance the section could carry in 7.5 s, with a 1 mm numerical floor and the usual maximum setback, resolved this on previously inspected hours. Decimetre rounding placed 60 of 906 entries outside the original wet mesh. Compute such a position against the runtime triangle at full precision if testing it further.

### Short reversals between stored hours

The [cadence test](cadence.json) uses 450 times strictly between the hourly samples and all 31 contacts. The last two times have no right-hand hour and are excluded. A precomputed set of 31 linear responses can represent the correction at constant depth using the original fifteen-minute discharges. The complete double-precision basis needs 4.18 MB on the original grid and 26.60 MB on the full grid.

| Original grid, six candidate openings | Hourly field interpolated | Basis with original quarter-hour input |
|---|---:|---:|
| Section flow RMSE vs prescribed input | 9.91 m³/s | 0.0000027 m³/s |
| Wrong entry directions before local correction | 403 / 2,700 | 397 / 2,700 |
| Wrong entry directions with local correction | 30 / 2,700 | 0 / 2,700 |

The gain needs both the timing input and the profile correction. A basis cannot recreate observations absent from the input. The rounded basis check rounds the reconstructed velocity field. It does not repeat the earlier coefficient-level single-precision test. Moving depth, wetting fronts, ambient currents and actual tracer integration of the polynomial still need tests.

## A separate timing defect in backtracking

The [unchanged tracer](roundtrip.json) routed every connected synthetic case correctly across both candidate network layouts. The control with no route stayed closed in 12 trials. Each test used the actual original shoreline with assigned currents near the mouths. The full solver tracked particles, while the synthetic velocities supplied an analytic timing reference.

* All 24 steady cases with five-minute exchanges first appeared back in the Bay 439–515 seconds late. [The internal handoff](arrival.json) was already 319–340 seconds late. The coarsest tested uniform call spacing with sub-minute timing in all 48 cases was 30 seconds.
* Sending the first call to the exact [ray approach](setback.json) plus 0.01 s reduced the steady event lag to 22–43 s. The sampled return still lagged by 142–218 s. [Two strict ordering failures](rounding.json) came from reverse elapsed-time subtraction at the 0.000000000000227 s scale.
* In a reverse sweep the network advances first. It can hand a parcel to a Bay still at the previous clock. That Bay previously moved the parcel for time it could not have spent there. [The isolated fix](backdate.json) waits for the recorded entry and splits a substep at that event. The largest steady position error relative to that **recorded** event fell from 45 m to about 0.000001 m. All 144 forward results matched in every parsed field. All 288 recipients, masses and event clocks were unchanged. All 115 native library tests passed in the disposable build.
* [A second regression](history.json) exercised simultaneous and staggered returns, fractional timestamps, a reversing current, exact zero-time returns and diffusion. There were 552 deterministic position comparisons and 18 random-sequence comparisons. The original moved 11 of 21 exact-entry checks, the candidate moved none. In six repeated circuits the original overshot by 90 m after each return, the proposed calculation matched all 13 event-scheduled positions including the initial state. Every repeated call at the same clock left both versions unchanged.

This proposed repair covers only a backward transfer from a network to a mesh. It cannot remove time spent waiting for a network to receive a mesh parcel. We did not establish runtime scaling with many distinct incoming timestamps, random path identity when the active step schedule changes, wetting and drying behavior, or general applicability to other transfer directions.

## Evidence

Use the [replay guide](reproduce.md), [verification results](checks.txt), [input index](sources.json) and [private trace manifest](bundle.json). The seventeen registered plans and corresponding notebook entries distinguish geometry checks, historical model inputs, idealized mechanism tests and build verification. No agency station observations, protected dates or production state were used in this study.
