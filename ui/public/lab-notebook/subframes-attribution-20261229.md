# Which channel or moving boundary made the biggest current discrepancy?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/subframes-attribution-20261229.html) · Hydraulics between archived forecast times · 2026-12-29 · completed

At the two largest discrepancies in the minimum-energy calculation the largest contribution came from a channel 32.49 km away.

## Question

Can we locate and explain the worst minimum-energy discrepancies instead of counting them only as missed tolerances?

## Method

Use the two previously found maxima for the tide-aware minimum-energy solution. Score no new time, and do not change the geometry, force series or solver. Recompute all 31 unit pressure responses on the real active wet subsets at the peak and the surrounding retained frames. Keep the tide and pressure loading at the indicated times. Repeat a few responses with opposite sign to verify linear superposition.

At each cell split the vector error into the change of the native pressure response with time at fixed linearly blended contact rates and the error in the energy solution for the missing quarter-hour flux. Keep the signed vector contribution for every contact. Check that reconstructed peak magnitudes reproduce the original comparison. Report when the largest contributor differs from the nearest edge.

Recover geographic coordinates from the archived source mesh only after verifying matching triangle, node and depth arrays. Recover the channel number for each contact from the earlier input record and reach order. Report depth, coordinate support, and channel index. No claim of a mapped place name or biological exposure.

## Measured

Require pulse antisymmetry to 10⁻⁶ m/s and recovered peak agreement within 10⁻⁵ m/s before attributing the error. Retain the two signed correction terms and contribution lengths side by side. Do not interpret the sum of lengths as a net discrepancy.

## Results

Both discrepancies occurred in original triangle 12737 near 38.04388° N, 122.16502° W. The nearest boundary contact belonged to channel 473, 6.66 km away. The strongest contributor in the pressure reconstruction was channel 434. Channels 51 and 300 followed.

At 22:45 UTC on 22 December 2026 the hourly discrepancy was 0.12932 m/s. The changing response contributed a vector of length 0.00050 m/s and the missing-input approximation contributed 0.12907 m/s. At 22:15 UTC on 21 December the corresponding four-hour values were 1.07425, 0.02826 and 1.06569 m/s.

Reversing the three test impulses reversed the current exactly. The 31 signed contributions reproduced each peak magnitude to within 2.23 × 10⁻⁸ m/s.

## Physics

A distant pressure correction can dominate a discrepancy even when a different contact is nearer. The separate lengths are not additive.

## Prediction

This decomposition concerns two selected points in a known synthetic tide. It cannot identify faulty channel measurements or a regional forecast bias.

## Decision

Track the transport supplied by the full section network in subsequent tests. Do not tune a local channel from this diagnostic.

## Limitations

These two selected maxima are forensic diagnostics. They cannot establish which locations dominate the whole seasonal error, how large an observed current is or whether other times improve.

A station hindcast cannot authorize an operational change. No deployment.

## Reproduction

Run quickcheck.py for the compact numerical audit, then use the linked replay guide for the complete computation. The input index records the archived forcing, solver and survey identities.

## Record history

- 2026-12-29 · Registered hypotheses, calendar and acceptance rules before the calculation.
- 2026-12-29 · Track the transport supplied by the full section network in subsequent tests. Do not tune a local channel from this diagnostic.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/subframes-attribution-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/subframes-attribution-20261229.json)
