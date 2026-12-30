# Can tributary temperatures forecast the water reaching Freeport?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/delta-heat-tributaries-20261230.html) · Bay-Delta water pathways · 2026-12-30 · completed

Earlier temperatures on three rivers helped estimate the water reaching Freeport during some periods. The main trial missed by 0.929°C compared with 0.862°C for holding the latest reading. No candidate passed every safeguard.

## Question

Do measured changes on the Sacramento, Feather and American rivers improve the incoming heat forecast?

## Method

Use Sacramento River temperatures and flows at Wilkins Slough, Feather River readings at Gridley and American River readings at Fair Oaks. Average positive discharge over the prior week to estimate each share. Use the mapped distances of 116, 139 and 60 km to Freeport. At an assumed half metre per second these correspond to 65, 77 and 33 hours.

Compare earlier daily temperatures separated by the time available for water to travel. Reduce the upstream change by the expected heat exchange and add the mixture to the recent Freeport daily mean. Keep the latest measured upstream state once later departures are unknown. Separately test slower and faster movement, the change in surface heat between arriving parcels and omission of each branch's change.

## Measured

Compare 6,547 intervals with measured temperatures and water entering the system over seven previously studied starts from August through November 2026. Use root mean square errors weighted by entering volume and then average starts equally. Require improvements on five starts and after every date omission against the original constant input, the last observation and the daily starting estimate.

## Results

The main trial cut error from 0.946 to 0.929°C but beat the latest reading on only three starts. Anchoring to the daily mean alone missed by 0.934°C. On the two October starts there was too little earlier coverage for that mean and the anchor used the latest recent reading.

At one metre per second the error fell to 0.807°C. This beat holding on five dates but beat the constant on only four. Slower travel gave 0.858°C and lost its advantage over holding when a start was removed. Including the change in surface heating gave 0.861°C. None cleared all tests.

On September 3 the mixture missed by 1.810°C, compared with 1.000°C when the Gridley change alone was left out. The seven-start error with that omission was 0.825°C. This prompted a separate instrument comparison.

## Physics

Changing the travel assumption changes which earlier temperatures reach the intake. A single speed or upstream share does not identify the actual transit of mixed water.

## Prediction

Earlier tributary observations carry information but the chosen transfer failed against the latest measurement. The faster estimate warrants testing against measured travel times.

## Decision

Retain the existing input. Compare flow on the actual day of departure and check whether the Gridley cooling reached nearby sensors.

## Limitations

The seven starts have no independent season. All 27,829 accepted earlier temperature and discharge records were retrieved later. Their timestamps meet the issue cutoff, but live availability is unverified. USGS readings include provisional data. The November 19 Gridley discharge history excluded 259 flagged intervals.

The travel speeds are hypotheses. Proportions measured far upstream can change with tributaries, diversions and storage. Heat exchange uses the same estimated depth and weather along each path.

## Reproduction

Run review_upstream.py in the evidence folder to check scores and controls without private measurements. README.md describes how to rerun the measurements with the original private archives.

## Record history

- 2026-12-30 · Registered the upstream weighting, forecast controls and missing-data rules before inspecting measurements.
- 2026-12-30 · Recorded both the better faster bracket and the failed tests. The main prediction was also sent through full downstream transport.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/delta-heat-tributaries-20261230.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/delta-heat-tributaries-20261230.json)
