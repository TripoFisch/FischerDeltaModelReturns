# Can the moving canals beyond the two entrances explain the internal tide?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/montezuma-discovery-lagoon-20261229.html) · Suisun Marsh · 2026-12-29 · completed

Keeping the one-way eastern assumption and adding entrance momentum reduced interior tide error by about 5% on six measured-tide replays. Separating the basins did not give a stable improvement.

## Question

Does the apparent response come from an unverified one-way restriction, the motion at each mouth or the motion in the residential waterways?

## Method

Use the same stage pair, original unilateral orifice with momentum retained and a separate two-storage representation after tracing actual paths.

## Measured

Aerial and mapped geometry, legal flow direction, water budget, mechanical work, amplitude, timing and level over original field windows.

## Results

The three map sources show a western route to the blind canal by DBD and a separate approach to DBI. A tempting small gap near the eastern bend is 431 m from the Lido polygon. The survey correction excluded it. Pumps and siphons are documented but no measured cross-levee flow was supplied.

With the original common pool, a 614 m eastern and 588 m western route and the original moving areas, mean centered interior error fell from 0.08393 to 0.07968 ft. Mean absolute error fell from 0.06551 to 0.06160 ft. The median absolute lunar phase error fell from 6.65 to 6.23 minutes. All six dates improved, including the five beyond the October pilot.

The error reduction remained positive under every registered gradient, common datum shift, travel-time sensitivity and supported window. A doubled gradient cut the gain to 0.00095 ft. Larger moving areas still improved the short-route case. Extended travel lengths at the original area gave 0.08456 ft, worse than the archive. A longer path is not automatically better.

Five analytical and transient tests passed. The principal case had 162 transitions to closure and 15,350 short steps with forward momentum under opposing head. Flow never reversed through the modeled one-way port. Refining from 30 to 15 seconds changed the level by at most 0.115 mm RMS. The separate western-arm study details the physically uncertain split alternatives.

## Physics

The water column can keep moving briefly after the pressure changes sign. The measured response is consistent with entrance inertia. The tests do not establish that a real one-way structure exists.

## Prediction

These calculations prescribed the measured future tide at DBI and an estimated pressure difference. The 5% reduction is a conditional response improvement. Independent regional prediction still requires a coupled simulation.

## Decision

Carry the short-route momentum term into the full network with identical controls. Preserve the other travel lengths and negative tests. Keep the deployed equations unchanged.

## Limitations

The simulation prescribes measured exterior water levels. Model gradients are a sensitivity study. Geometry and operating conditions remain uncertain.

## Reproduction

Use discovery-route.md and the source digests to verify the waterways. Run discovery_arm.py build offline. Then run discovery_arm.py oct03, discovery_arm_review.py oct03, discovery_arm.py aug19 nov02 sep03 oct18 nov19 and finally discovery_arm_review.py without an issue filter. The archive, primary and sensitivity cases use identical DBI and DBD windows.

## Record history

- 2026-12-29 · Registered before inspecting the new numerical results.
- 2026-12-29 · Completed physical, numerical and sensitivity checks. The short one-way momentum case advanced to the independent coupled study only.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/montezuma-discovery-lagoon-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/montezuma-discovery-lagoon-20261229.json)
