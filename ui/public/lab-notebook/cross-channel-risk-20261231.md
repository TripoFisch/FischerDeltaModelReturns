# How much can an uncertain gate schedule change the next two weeks of flow?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/cross-channel-risk-20261231.html) · Forecast scoring · 2026-12-31 · completed

Closing the Delta Cross Channel two days after each launch lowered the later Sutter flow error by about 10% in the original network. Error increased at seven of ten gauges. Three fixed gate strategies failed in both networks.

## Question

Would holding the Delta Cross Channel at its initial opening or closing on a preset alert horizon improve the two sloughs without harming other stations?

## Method

Run six permitted historical windows with the original and linked networks. Reproduce 12 original controls, then test 36 alternatives. Preserve the last known setting, close over an hour starting after two days, or do so after seven days. A closed gate stays shut.

Verify unchanged water through issue, all other forcing schedules, the applied aperture, zero unsupported bank exchange and both water balances. Compare with the same archived DSM2 run and gauge samples for each control. Keep both weeks, earlier and later windows, start omissions, gauge positions and tidal timing.

Count operating events separately from samples. Report the range across the three scenarios, the number of measured flows in that range and any lack of support.

## Measured

Matched flow RMS error in m³/s, mean-removed stage error in metres, strong wrong directions, absolute tidal timing error, common coverage, event counts and the spread of conditional flow scenarios.

## Results

All 48 hydraulic receipts passed. Operator records showed open gates at each of six starts and 11 distinct changes in the following windows. None had a verified issue-time receipt. The reconstructed archive already had gates shut on November 19. All three alternatives therefore followed the same trajectory on that start.

Across supported later starts, base Sutter RMS flow error was 47.93 m³/s versus DSM2 at 47.89. Holding the gate setting raised it to 51.91. Closing after two days reduced it to 43.38 and cut strong direction misses from 955 to 750. Closing after seven days gave 47.23. These use 5,266 matched samples at the Bureau position.

Closing after two days raised later Steamboat error from 41.84 to 43.25 m³/s on 2,667 pairs. At the Delta Cross Channel gauge, only October 18 met the later coverage rule. Error there rose from 49.61 to 109.32 m³/s on 1,340 pairs, despite fewer wrong directions.

At the ten supported later gauges, holding or closing after two days improved three flow errors and worsened seven in the original network. Closing after seven days improved two. In the linked network the respective counts improved were two, three and two. No member passed the timing, stage, direction and flow rules.

The combined slough assessment used four starts with 5,181 simultaneous readings. Where the three base alternatives differed, 1,117 of 3,401 measured totals were in their range. On November 19 their range was zero and the combined error remained 94.52 m³/s.

## Physics

Closing a competing outlet changes the distribution of water and the upstream tide. A setting that helps one branch can worsen its neighbor and the main stem. A false closure already present at launch cannot be corrected by keeping the gate closed.

## Prediction

These conditional scenarios do not predict future gate decisions. The improvement at Sutter did not hold across the network. The static three-member range is not a calibrated forecast interval.

## Decision

Reject all three fixed schedules in both networks. Preserve the existing gate rules and obtain time-stamped gate positions and notices before testing a prospective control.

## Limitations

The station groups have unequal support. The later Delta Cross Channel result is from one eligible start. Repeated observations are not separate gate events.

The historical water and gate inputs were reconstructed. These simulations test a single mechanism and cannot rank actual issued forecasts.

## Reproduction

Use risk_flow.py, grade_risk.py and verify_risk.py with the six previously opened controls as described in reproduction.md.

## Record history

- 2026-12-31 · Registered the protocol before opening new results.
- 2026-12-31 · Reject all three fixed schedules in both networks. Preserve the existing gate rules and obtain time-stamped gate positions and notices before testing a prospective control.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/cross-channel-risk-20261231.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/cross-channel-risk-20261231.json)
