# Is it possible to bound coarse layers and keep every vertex budget?

The joint four-profile projection moves 23 of 1,203,032 half-edge means by at most 0.00475 m/s to meet the per-layer bounds. Even then, six of 1,352,560 supported coarse face-layers oppose an active direct trace. The open question is structural feasibility under all the constraints at once. Continue on precisely the same four profiles. This is a numerical stress test on previously examined cases. No new stations, input data or measured skill claims.

## Local circulation hypothesis

Recover the linear response of every coarse transport to a change in each shared primal half edge. Verify the response by a separate direct face integration. On each conflicting coarse edge, first allow a common circulation shift around each incident fully connected interior vertex. This is a conservative correction because equal shifts on a cycle leave all sector divergences intact. Require zero change of the adjusted depth mean at every corrected half edge. Leave all three Gate discharges unchanged by layer. Impose every layer limit and the coarse direction bound on every face touched by the correction. Retain existing external half-edge fluxes.

## Two alternatives

1. Relax only the sector condition. Allow separate responses on incident primal half edges, retaining their depth means, each dual median, each layer's vertex budget and every direction limit. Minimize the changed speed in the available aperture. Include every affected coarse face in the verification and retain all failures.
2. A second independent degree of freedom is depth redistribution within the half-edge bounds. If holding the exact preferred depth mean remains infeasible, allow the smallest possible change of that mean inside the intersection of the layer and bulk envelopes. Run the same safety checks including every affected bulk edge. Preserve all Gate layers, all fixed medians, wet support and external traces. Report whether this change disturbs any bulk budget. Do not count it as passing the locked-total test.

## Thresholds

Identify conflict where both supported normal speeds exceed 0.10 m/s with opposite signs. At a corrected face require at least the sign of the active source, without reversing a previously agreeing layer. Do not create another such conflict on any supported coarse edge. Report slack disagreements separately. For the closure checks require paired half-edge and coarse transport errors below 1e-6 m³/s and no violation of the individual source limits. Use direct constrained solutions only. If a numerical method cannot certify feasibility report it as unresolved and keep the measured result. Report how far each correction moved the local current relative to the original. Exclude an option that relies on extreme changes beyond the supported envelope.
