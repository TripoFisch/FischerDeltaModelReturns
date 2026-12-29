# Chesapeake laboratory comparison

The [frozen parameters](chesapeake.md) distinguish the apparatus, forcing, terrain proxy and missing conditions. The reported tide range was 1.9 ft at Vienna in the Nanticoke. The calculation with San Francisco settings gives 2.031 ft. The difference is **+4.0 cm**, compared with +21.3 cm if Vienna simply followed the 2.6 ft ocean tide without attenuation. One rounded physical observation cannot establish general accuracy.

![Calculated ranges and the Vienna tide response](chesapeake.png)

## What reached the receiving site

We found a connected 10,775.8584 km² tidal area with 11,224 distinct 1.2 km-grid water patches. The accepted western forcing in the rotated array corresponds to the eastern ocean side on the map. Its open width is 29.94 km. An eastern sensitivity moves that cut by 1.2 km. A separate landward alternative left 13 wet pixels facing its artificial closing line and was dropped before a tide solve. The [terrain report](chesapeake-route.json) records the retained component at each mesh and the unsupported upstream sites.

The case ratio at Vienna was 0.781 of the ocean amplitude. The reported laboratory ratio was about 0.731. The model's wrapped lag was −4.89 hours, equivalent to 7.53 hours later within a 12.4206-hour cycle. We have no matched observed phase to compare and cannot infer a travel time from one periodic phase. Six modeled patches within 1 km of the proxy yielded 2.004–2.043 ft.

| Single change | Range in feet | Difference from reported lab range in cm |
| --- | ---: | ---: |
| None | 2.031 | +4.0 |
| Ocean cut moved 1.2 km east | 1.906 | +0.2 |
| 1.8 km mesh | 1.972 | +2.2 |
| Mean low water depth | 1.735 | −5.0 |
| 12.0 hours | 2.001 | +3.1 |
| 12.5 hours | 2.037 | +4.2 |
| No rotation | 1.847 | −1.6 |
| Half reference speed | 3.583 | +51.3 |
| Twice reference speed | 0.703 | −36.5 |

The extra digits allow comparison of numerical runs. They exceed the precision of the physical answer. In particular, the closest sensitivity is within the nominal rounding of the published 1.9 ft. The historic offshore forcing location, cam period and exact station location would be needed before interpreting this difference. Lowering or raising the friction made a much larger change than moving between the two mesh sizes.

The [full comparison](chesapeake-tide.json) includes each case's power and volume checks at unit boundary amplitude. All nine accepted cases have normalized residuals below 5 × 10⁻¹². The table inflows for the three Nanticoke branches total 24.01 m³/s. The text gives 23.81 m³/s. The listed Bay-wide rows in the web transcription total 69,880 ft³/s against a stated 70,000 ft³/s. This can involve rounding or transcription. Neither set contributes an oscillating source in these equations.

**Decision.** Retain this as a separate physical check on tide propagation. The comparison tests a proposed set of equations, without a production Chesapeake implementation. Neither the modeled steady salinity nor dye transport was evaluated. The entrance sensitivity and large drag response argue against selecting parameters from this lone known answer. A stronger transfer test needs the physical bed, an explicit period, water-level traces along the route and measured uncertainties.
