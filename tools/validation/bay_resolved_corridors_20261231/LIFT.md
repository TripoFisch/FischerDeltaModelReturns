# Can a local circulation keep both the current direction and the original water balance?

The uniform reconstruction had a lower San Pablo corridor volume discrepancy than the bounded version, 0.051 versus 0.538 m/h. The direction limits matter, but clipping an isolated half-edge can redistribute the whole local budget within a vertex. This additional experiment asks whether an exactly conservative adjustment over several adjacent faces can meet the same limits first.

## Frozen support

Keep both prior regional grids, releases, forcing, axes, all 27 time steps and masks. Use every shared half-edge independently of geographic name. Compare uniform and previously bounded transport, retaining the original external condition. Keep both controls on the exact same basis. Identify which retained cells and original grid contacts cause the largest changes to the storage residual, with no local tuning. Preserve the thresholds previously registered for active flow, half-edge envelopes and direction.

## Conservative changes before limiting

On the six subdivisions per original triangle, add an outward flux equal to a scalar at the last point of each counterclockwise face minus the scalar at its first point. This telescopes to zero on every small triangle. Keep the scalar zero on every original exterior vertex and edge midpoint and on all retained vertices. Thus fully supported retained-edge integrals stay fixed. Do not assume this changes measured gauges. Verify all integrated increments independently.

A. Allow a circulation value on a shared original edge midpoint. The two adjacent outward half-edge corrections must match. Choose the increment nearest zero inside the intersection of their registered envelopes and the median flow limits. Infeasible pairs retain the original limiter on that edge.

B. Permit vertex-centred changes at interior vertices absent from the retained mesh. Test a local solve over the affected vertex stars, permitting simultaneous midpoint changes to recover otherwise conflicting pairs. Keep all untouched edges and strict boundary conditions. Check both the original median and diagonal directions wherever available. Try a separate relaxation allowing affected centroids to move while maintaining the same divergence. Limit the speed change from circulation on each median and diagonal to 0.10 m/s plus 10% of its original normal speed, with no reversal of active flow.

C. When a complete solve is blocked, quantify a hybrid response. Choose the bounded circulations minimizing remaining normalized half-edge excess over the individual intervals. Apply the established saturation only to residual violations. Report fallback counts, magnitude, the resulting local redistribution, changes of active direction and water-budget consequences. A small regularizer or tie break may ensure uniqueness. Do not label a partial repair an exact circulation.

For every candidate, compare cell water rates, altered internal assignments, signed flow, active direction changes, coast and island constraints and speed magnitudes. Require conservation of each native vertex to 1e-6 m³/s, no new active opposing directions against agreeing original elements or supported bulk edges, and no increase over the bounded residual in channel, shoals or geography-wide tests before recommending wider work. Record every failure. No operational change.
