# Does resolving each bend and each tidal flow reversal improve the moving-water correction?

Registered 2026-12-30T16:09:15.434286+00:00.

Can a resolved current and local bearing across a transport cell rescue a directional heat-exchange effect that was uneven across stations?

A channel can change direction from one reach to the next. Its upper and lower ends may even carry water in opposite directions as storage changes. Multiplying a spatially averaged current by a spatially averaged tangent then misses wind work where flow and orientation change together. The previous [reach average](slip.md) separated two directional controls but failed the inland safeguard.

Keep the previous seven launch dates, archived pre-issue air and water inputs, native limits and 95% area-time minimum. Use the DWR line oriented from upstream to downstream and divide its length among the transport cells in the same order as the solver. Compute each mean unit tangent from its geographic endpoint displacement over the subpath length. Verify that the length-weighted mean matches the previous orientation. Compute cell discharge by linearly interpolating the signed end flows to the cell center, as in the sediment shear calculation. Divide by the same section area as the previous study. Keep previous low area, large speed and missing wind exclusions. Do not alter water motion. Do not use gauge positions to infer currents. Use the same RMS relative wind approximation as before.

Primary uses both cell bearings and interpolated flow. The first alternate varies cell flow while using the full-channel bearing, the second varies bearings only at the full-channel flow. Include the previous reach result unchanged and require both errors to improve over it and both alternate treatments in addition to shared gates against the original solver. Verify limits for a straight channel, a folded channel and a signed end reversal. Report split-flow exposure, mapped area-time coverage and RMS speed change. No promotion based on this development period alone.

See [shared controls and decision criteria](design.md).
