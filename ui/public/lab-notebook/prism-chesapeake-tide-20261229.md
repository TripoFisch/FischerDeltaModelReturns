# Does the Bay physics transfer to the Chesapeake physical model?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/prism-chesapeake-tide-20261229.html) · Bay and coastal interfaces · 2026-12-29 · completed

With San Francisco settings, the model transmitted a 2.031 ft tide to Vienna against the 1.9 ft laboratory response.

## Question

Without tuning, how much of the USACE laboratory tide reaches Vienna under the rotating depth-integrated equations being tested on San Francisco Bay?

## Method

Run the same passive rotating harmonic balance, water connectivity and wet-patch rule used for San Francisco Bay. Force the main Chesapeake mouth with a single 1.3 ft amplitude at mean zero. Close the canal for this perturbation. Keep the San Francisco settings of 0.020 Manning, 0.5 m/s reference speed and latitude 38. Use a 1,200 m primary mesh on the resampled 60 m water mask where the source allows and 1,800 m for a resolution check. Use the NOAA mean low water chart plus a uniform 0.35 m as approximate mean depth. Include a zero offset check. No terrain parameter depends on the Vienna answer.

Use a 12.4206 h test period as an explicit M2 assumption. Repeat with 12 and 12.5 h. Compare no propagation, no rotation, twice and half the linear drag. Report all variants, including weak or divergent results. For the steady inflows report both the narrative and table values and explain their treatment. Their zero harmonic forcing and zero density coupling under the linear assumptions are limitations. Do not compare dye travel times without a separately registered conservative tracer model.

Keep any exact gap between the offshore model boundary and the surveyed mouth explicit. Use the nearest connected wet point to NOAA Vienna, report local sensitivity within 1 km and require a wet site within 500 m. Compare sensitivity to nearby gates where physically recoverable. Exclude unsupported cases, with reasons. Do not choose settings from the known answer.

## Measured

Compute the predicted Vienna high-to-low range, the lab range difference, the tide amplitude ratio and phase. Check volume and energy using the existing 1e-7 relative tolerance. Any loss of passivity, inconsistent datum, missing route or excessive mismatch blocks a model recommendation. One physical point cannot promote a method.

## Results

The reported ocean range was 2.6 ft. The calculated ratio was 0.781 and the laboratory ratio about 0.731. The tide range was 3.99 cm too large, compared with 21.34 cm too large under direct transmission. The model phase has no measured counterpart here.

The 1.2 km calculation retained 11,224 water patches over 10,775.86 km². The coarser 1.8 km mesh gave 1.972 ft. Moving the ocean boundary 1.2 km east gave 1.906 ft. The nine accepted cases met the numerical tolerance. The inshore alternative was withheld.

Half and double the reference speed gave 3.583 and 0.703 ft. The resulting spread greatly exceeds the observed difference between the base case and the one-decimal laboratory figure. Source discharges have no oscillating contribution in this linear model.

## Physics

The test carries fixed Bay research equations into a second physical setting. Neither background advection nor source salinity affects this linear approximation. Model geometry, phase and forcing details remain incomplete.

## Prediction

The response is closer to one laboratory value than a uniform tide. It establishes no prospective forecast skill, field accuracy or advantage over another forecast model.

## Decision

Retain the physical benchmark only. Do not select the apparently closest cut or modify friction from this one case.

## Limitations

The physical station and public survey may differ in location, date, roughness, depth and wave forcing. Report a transfer diagnostic, never a measured field score, replication or forecast comparison.

Historical measurements can have been revised. First receipt is unverified. No deployment.

## Reproduction

Run quickcheck.py for the compact numerical audit, then use the linked replay guide for the complete computation. The input index distinguishes archived station files, terrain and historical publications.

## Record history

- 2026-12-29 · Registered hypotheses, calendar and acceptance rules before the calculation.
- 2026-12-29 · Retain the physical benchmark only. Do not select the apparently closest cut or modify friction from this one case.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/prism-chesapeake-tide-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/prism-chesapeake-tide-20261229.json)
