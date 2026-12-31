# Will an initially correct water property stay in step with the original forecast?

Before inspecting property changes, freeze the same 31 December 2026 04:45 issue and the original profiles used in the adjacent pressure-volume study. This is an internal numerical transfer test. Reconstructing the originating forecast does not measure the accuracy of NOAA or Sturgeon against independent gauges. No later publication, reserved observation, new data request or live system change.

## Comparison

Use pressure volumes from complete wet-distance paths, preserving assignment of every native vertex to exactly one retained seed. Keep the same regional, channel and shoal masks for reporting. Compare the three four-hour runs starting 07, 11 and 15 UTC and a separate continuous 12-hour run starting 07 UTC. Start each with the original volume-weighted salinity and temperature profile reduced to its depth mean. Compare the end with the matching original field, available in the sealed source, and with holding the starting concentration. A continuous run cannot reset at intermediate property times. Do not use any later scalar as an input or interpolation weight. Water levels and currents throughout the test are contemporaneous values from the same already issued forecast.

At each edge group only original median faces between different owners. Compute signed normal transport with the affine median depth, preserving each contributing current. Integrate at originally issued instants and intervening midpoint states. Keep positive and negative volume rates independently before merging pairs. Check their signed sum on both owners. The first tests use one depth mean per volume, so vertical exchange, unresolved shoreline sources, temperature forcing and diffusion remain outside scope.

## Transport candidates

A. Use an upwind concentration with the net signed transfer per pair. This low-order benchmark should preserve a constant and avoid creating new extremes.

B. Allow simultaneous flow in opposite directions. Use each origin’s upstream concentration at its own outgoing rate. Compare how much this changes numerical mixing. Additional gross transport may amplify the loss of tracer structure.

C. Use a centred high-order transport as a provisional correction of the monotone upwind transport. Limit each antisymmetric correction according to the receiving and sending volumes’ room within their local neighborhood's concentration range. Compare both directional treatments. Limit both species independently. Neither new extrema nor a hidden change of total mass is permissible. Check transfer pairs, conservation to round-off and a monotone Courant step. A stable but inaccurate scheme remains a failed attempt.

## Open-domain and storage limits

Prescribe water volume from the issue. Use no prescribed exterior tracer. Any unmatched incoming or outgoing water, including missing external inflows and differences between pressure approximation and the archived surface, carries the local concentration. Track this implied scalar volume explicitly. Include it in a separate mass ledger and do not interpret the result as a closed tracer balance. Report the size of these terms. Withhold a recommendation at unsupported boundaries even if a numerical discrepancy declines. Score interior pressure volumes with complete geometric support separately, and keep all penalties visible.

Choose time steps from water volume and gross incoming rates before scoring, with a maximum incoming fraction of 0.65 per step. Record computational cost. Keep the same clock for paired candidates, test with smaller steps if feasible, and compare full-supported wet-area and water-volume weighted RMS errors, biases and changes of error by region. Include at least the San Pablo corridor, the four eastern reaches and the full common footprint. Highlight all locations or quantities where holding the original state wins. Do not tune to the results.
