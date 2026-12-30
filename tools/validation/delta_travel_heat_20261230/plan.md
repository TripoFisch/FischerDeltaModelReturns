# Can travel time keep one thermometer from overruling a warmer or colder reach?

Registered before calculating any of these travel adjustments or inspecting September 18 errors. The earlier full-network temperature experiment and six paired-withheld replays showed that a large spatial correction might help overall and still harm Rio Vista when the thermometer drops out. This study tests thermal initialization only. No bed exchange. Keep every hydraulic and meteorological input unchanged. No changes to any existing model, clock, receipt or forecast.

Use the same six starts and observation snapshot as the [water temperature study](../delta_thermal_memory_20261230/plan.md). Separately check September 18, 2026 at 08 UTC with seven days of spin-up and 14 days to score. That date was already studied for riverbed exchange and is new to water initialization. It is a supplemental retrospective test, outside the six-start summary. No other dates. Never open protected campaigns. The forcing archive is from a later retrieval. It can contain hydraulic information unavailable at issue.

Use the exact old control with missing forecast weather. Apply the registered 25-hour CDEC temperature history, station exclusions, minimum donor support, safe temperatures, no correction above 3 °C, post-issue matching, and water and restart energy checks from the earlier study. No post-issue gauge value can influence initialization. If the update is unsupported, score the control. Analyze these two settings separately.

1. Eligible means that every interior thermometer can supply its own history if available. Compare to earlier full-data D and E.
2. Paired exclusion removes MAL and HOL together, RVB and OH4 together, then BDL and TRN together. Score only that fold's omitted pair. Compare to the earlier partial-data D and E. No observations at either target enter that fold. The comparison with holding the target's latest reading can use the target's own reading in either setting.

D spreads departures harmonically in proportion to recent absolute water exchange. E also restores toward zero in proportion to issue water volume divided by 25 hours. Reproduce those two methods on the new date and use the exact six original comparison arrays for the other dates.

## Transport hypotheses

Use only the 25 hours through issue and the volume at issue. Treat each end of each channel and each operating pool opening as a link. Estimate each direction of flow separately by its positive transported volume over the observation interval divided by that interval. For a positive downstream channel discharge, water enters the channel from its upper junction and leaves toward its lower junction. Positive opening flow enters the pool. Charge half the current channel or pool volume per crossing divided by that direction's mean discharge. This estimates time from a volume centre to an end or vice versa. Junctions have no volume. A closed direction has no path. This approximation neglects the sequence of tidal reversals.

T, primary. Split the D interpolation into its influence from each individual thermometer. Reduce each contribution by exp(−t / H) where t is the shortest directed transit time from that donor and H is the 25-hour observation period. No influence from an unreachable donor. Local anchors stay fixed. The shorter the fraction of a tide spent reaching the water, the more the observation can inform it. H is a fixed memory assumption.

U, alternate. Combine donor discrepancies according to their exp(−t / H) weights, retaining the decay of the closest arrival. At instrumented channels use the local discrepancy exactly. This tests a direct travel-time predictor that dispenses with harmonic interpolation.

V, alternate. Retain D where the net current is favorable or balanced. Penalize propagation against net flow by charging only the adverse fraction of travel time on each directed link before finding shortest paths. Use max(0, reverse minus forward) divided by total exchange for this fraction. This deliberately optimistic limit tests whether tidal exchange and flow direction matter more than absolute elapsed time.

Apply one increment to the temperature of wet channel and pool cells. Leave flooded areas, inflows, water, observation metadata and later weather untouched. Run the full original solver thereafter. Require exact reproduction of all control channel digests, agreement with the earlier sensor supports, stable finite corrections and relative heat and restart errors less than 1e-7.

## Checks and decisions

Use root mean square temperature error in °C, balanced by station within each date and then by date. Show counts, signed error, each site, day 1, days 2 to 7 and days 8 to 14. Report simultaneous last-reading comparisons on common support only. Prioritize the paired case. For a promising T require a decrease against the unadjusted control on the six dates in both settings, at least four improving dates in each setting, a gain after leaving out each date, every station and lead mean within 5% of the original or better, decreased paired Rio Vista error versus D, and mean error no higher than E in the paired setting. Report separately whether eligible T matches D. Require lower mean error on September 18 versus the original in each setting and no greater than 5% degradation at paired Rio Vista against the original there. Missing Rio Vista support makes the independent check inconclusive. Echo the same checks for U and V as exploration, never select by the best date or site. No operational change from these reused periods.
