# Is a single forecast wind direction representative across the Delta?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/heat216-windfield-20261230.html) · Bay-Delta water temperature · 2026-12-30 · completed

The local forecast reduced wind-direction error in the available records. Only four launches supplied data for the main comparison. Rush Ranch accounted for 281 of the 315 usable winds.

## Question

Do native GFS wind vectors near each instrument better match observed directions than the common central vector used for heat exchange?

## Method

The signed tide correction depends on both eastward and northward winds. The earlier air check isolated the eastward component. A small score at the regional scale can still hide a wind blowing toward the opposite bank. Airport data describe the atmosphere over land. Rush Ranch is an independent instrument in the western marsh, though its forecast grid cell is shared with Travis.

## Measured

Angular difference, cosine loss and opposite-direction frequency on same-time speed and direction pairs at KSAC, KSCK, KSUU and SFXC1.

## Results

Registered before comparing these estimates.

At measured wind speeds of at least 2 m/s and a 30-minute tolerance, equal-site, equal-date mean angular error fell from 73.4° with the central forecast to 67.4° locally. Mixing both forecasts gave 69.5°. Mean cosine loss was 0.782, 0.707 and 0.735 respectively.

Local error grew from 41.6° on day one to 60.0° on days two through seven and 75.3° after the first week. About 35% of the weighted local comparisons pointed more than a right angle away from the measured wind.

At 15 minutes, 278 pairs gave local error of 65.2° and central error of 72.9°. Retaining measured winds over 0.1 m/s gave 423 pairs at 30 minutes and 415 at 15 minutes. The local average remained lower, but no station supplied the required 50 matches on five starts.

The first three launches had no qualifying wind observations under the primary filter. The October 3, October 18, November 2 and November 19 launches contributed 36, 88, 72 and 119 matches respectively. Sacramento Executive supplied only eight measurements and locally performed worse.

## Physics

Air motion close to the Delta matters for heat exchange. A common forecast direction misses many local winds, particularly late in the forecast. There is little evidence over water away from Rush Ranch, and the western instruments share a GFS grid location.

## Prediction

The comparison passed both main lead bands and every date omission with data. It could not satisfy the five-start or station support requirements. The wind test makes no water-temperature claim.

## Decision

Keep local wind direction experimental. Evaluate a direct thermal transfer without reading any later observed winds into the forecast.

## Limitations

No independent season, timely water observation receipts, instrument calibration error bounds or timing-matched competitor forecast. Keep every protected period closed.

The result weights each station and launch having data equally. Three absent launches cannot establish an improvement. Airports and marsh instruments do not measure wind over every channel. The archived point forecast source was retrieved later.

## Reproduction

Run python -IB tools/validation/heat216_optics_20261230/audit_windfield.py from the repository root to recheck the paired evidence. The reconstruction guide lists the earlier archive dependencies and replay commands.

## Record history

- 2026-12-30 · Registered the study before evaluating its new estimates at 2026-12-30T16:13:53.010379+00:00.
- 2026-12-30 · Keep local wind direction experimental. Evaluate a direct thermal transfer without reading any later observed winds into the forecast. Recorded at 2026-12-30T16:17:07.122499+00:00.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/heat216-windfield-20261230.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/heat216-windfield-20261230.json)
