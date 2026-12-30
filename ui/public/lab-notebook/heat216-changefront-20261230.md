# Can the regional crossing time of a weather front improve the air temperature forecast?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/heat216-changefront-20261230.html) · Bay-Delta water temperature · 2026-12-30 · completed

Using estimated front travel time to align western and eastern air made weather accuracy worse.

## Question

Can a moving temperature front preserve information lost when we average the west and east at each hour?

## Method

A warm or cool front can arrive at different hours across a river network. One concurrent average reduces sharp transitions and risks giving a mixed signal to all channels. The existing forecast provides western and inland temperatures and modeled eastward travel in six hours.

## Measured

Seven existing runs, with water and weather forecasts overlapping 334 hours on six and 332 on the last. At 30-minute tolerance there are 753 Sacramento, 748 Stockton, 733 Travis and 334 Rush Ranch air temperature matches. At 15 minutes Sacramento has 752. The daily check uses 94 monitored days with at least four time slots and at least two air stations each.

## Results

Registered before comparing these estimates.

At 30-minute tolerance, the directional timing method gave 4.637°C over the four station records. The unshifted regional forecast scored 4.114°C and the two-weather mean 3.711°C. No launch improved on both controls.

A fixed three-hour shift gave 4.493°C and reversing the shifts gave 4.457°C. Neither improved the full result. Daily mean errors remained above 3.39°C versus 2.89°C for the pair.

## Physics

The displacement inferred from horizontal wind does not establish that the east and west temperature fields are one front at different phases. Daily solar heating remains tied to the local clock.

## Prediction

None of the alternatives transferred from assumed air transport to better measured regional temperatures. Further coupling to water is unwarranted.

## Decision

Reject the directional air shift and keep the station clocks unchanged.

## Limitations

No established timely water receipts, instrumental uncertainty guarantees or timing-matched competitor forecast. Keep every protected period closed.

Travis and Rush Ranch have different observed temperatures and share a model forecast grid cell. These are air temperature errors at reporting sites. Actual late deliveries remain unknown. The same development dates have informed earlier tests.

## Reproduction

Run python -IB tools/validation/heat216_change_20261230/audit_changefront.py from the repository root to recheck the paired evidence. The reconstruction guide lists the earlier archive dependencies and replay commands.

## Record history

- 2026-12-30 · Registered the study before evaluating its new estimates at 2026-12-30T18:41:37.236447+00:00.
- 2026-12-30 · Reject the directional air shift and keep the station clocks unchanged. Recorded at 2026-12-30T18:44:02.339725+00:00.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/heat216-changefront-20261230.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/heat216-changefront-20261230.json)
