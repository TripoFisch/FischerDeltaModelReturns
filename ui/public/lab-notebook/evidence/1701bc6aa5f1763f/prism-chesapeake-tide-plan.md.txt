# Does the Bay physics transfer to the Chesapeake physical model?

Without tuning, how much of the USACE laboratory tide reaches Vienna under the rotating depth-integrated equations being tested on San Francisco Bay?

## Design

Run the same passive rotating harmonic balance, water connectivity and wet-patch rule used for San Francisco Bay. Force the main Chesapeake mouth with a single 1.3 ft amplitude at mean zero. Close the canal for this perturbation. Keep the San Francisco settings of 0.020 Manning, 0.5 m/s reference speed and latitude 38. Use a 1,200 m primary mesh on the resampled 60 m water mask where the source allows and 1,800 m for a resolution check. Use the NOAA mean low water chart plus a uniform 0.35 m as approximate mean depth. Include a zero offset check. No terrain parameter depends on the Vienna answer.

Use a 12.4206 h test period as an explicit M2 assumption. Repeat with 12 and 12.5 h. Compare no propagation, no rotation, twice and half the linear drag. Report all variants, including weak or divergent results. For the steady inflows report both the narrative and table values and explain their treatment. Their zero harmonic forcing and zero density coupling under the linear assumptions are limitations. Do not compare dye travel times without a separately registered conservative tracer model.

Keep any exact gap between the offshore model boundary and the surveyed mouth explicit. Use the nearest connected wet point to NOAA Vienna, report local sensitivity within 1 km and require a wet site within 500 m. Compare sensitivity to nearby gates where physically recoverable. Exclude unsupported cases, with reasons. Do not choose settings from the known answer.

## Evidence and decision

Compute the predicted Vienna high-to-low range, the lab range difference, the tide amplitude ratio and phase. Check volume and energy using the existing 1e-7 relative tolerance. Any loss of passivity, inconsistent datum, missing route or excessive mismatch blocks a model recommendation. One physical point cannot promote a method.

## Calendar and protection

Independent physical benchmark on the 1970s Chesapeake Bay model as described in USACE Chesapeake Bay Study Supplement C (1984) pp. C-61 to C-63. No solver version change. Reuse existing frozen Sturgeon research equations, no acquisition of verification series, no SF forecast calendar, no 2025 or protected C97, Delta or other holdout records. Only public reports, station metadata and historical terrain. Do not retune on the reported response.

## Limits

The physical station and public survey may differ in location, date, roughness, depth and wave forcing. Report a transfer diagnostic, never a measured field score, replication or forecast comparison.
