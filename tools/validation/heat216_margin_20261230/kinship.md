# Can forecast water origins identify which thermometers should move together?

Registered 2026-12-30T15:24:10.761872+00:00.

Would similarly renewed water make a more appropriate guide to gradual temperature changes than every point in the basin?

River, marine, drainage and previously stored water carry different temperature histories. Their measured-point concentrations in passive transport runs can change through a tide and need not resemble channel distance.

Use the slow trajectories, eligibility and one-day delay from the [shared forecast](coherent.md). Use the [fixed heat-marker source classes](../delta_water_tags_20261230/trace_heat.py) in all seven water simulations. Confirm time, station, gauge and original water associations and compare the recomputed six-site source partition with its receipt. Reject unsupported or materially negative fractions and record the maximum partition error. Normalize to one only after verifying the earlier tolerance. Do not assume newly injected and initial water have the same origin.

For a pair of sites, estimate commonality as the sum of the smaller concentration in each of four tracked source classes. Average this affinity over 25 hours of forecast forcing using the same centred windows as the earlier slow trajectory. It lies between zero and one. Weight each site's contribution by the square of commonality. Use the weighted mean of the other sites' predicted slow changes. The primary exchange strength is 0.5 times the average squared commonality across eligible neighbors. Compare the original unweighted half adjustment, a stronger graph borrowing the weighted mean with a constant one-half weight and a narrower graph using only the best-matched other site (average equal matches). If the required histories or positive affinities are missing, keep pair.

Also test the reciprocal. Borrow when the forecast is dominated by the initial rather than replaced water, by multiplying the primary correction by its 25-hour mean initial-water fraction. Keep all prespecified checks, station and date exclusions, and record the worst exposure mismatch. These are input overlaps, not proof of flow between two particular locations.

See [shared controls and decision criteria](design.md).
