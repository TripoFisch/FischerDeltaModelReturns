# Can historical water patterns resolve a flattened floodplain?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/delta-flood-flats-20261230.html) · Bay-Delta water pathways · 2026-12-30 · completed

Other winters were useful guides to the water boundary, but resolving equal elevations alone supplied little of that gain. At peak sampled flow the water indicators disagreed across more than a thousand cells.

## Question

On the broad surface mapped at exactly 3.89 m, can other winters separate wet channels from fields without overriding measured relief?

## Method

Use only the previous six paired dates. Rank heights at one centimetre, with ties broken by water frequency from other winters. Compare with two fixed reflective tests from the same overpass and both earlier cloud masks. Do not change any elevation or operational flow.

## Measured

Report spectral support, false and missed water, side and total errors with the earlier reference and independent classifications. Retain failures.

## Results

On 39,311 jointly valid pixel observations, shortwave infrared disagreed with the water flag 2,585 times and near infrared 2,172 times. On 13 April 2006 the three estimates were 3,902, 3,351 and 2,872 wet cells respectively out of 6,600.

At equal estimated area, breaking only elevation ties with other winters lowered disagreement from 18.56% to 18.05% against the water flag, 16.35% to 16.10% against the shortwave test and 19.54% to 18.91% against near infrared.

Of 199 fewer water flag errors, 197 came from 23 January 2006. With extra cloud clearance the improvement shrank to 19.00% versus 18.98%. The tie rule lost to finer western entry on all three labels in the stricter screen.

Ignoring elevation and ordering solely by other winters with terrain as a tie breaker gave 12.03%, 9.91% and 13.04% disagreement. This confirms a repeatable spatial pattern without establishing an elevation or flow pathway.

## Physics

Consistent historical water patterns point to unresolved placement, but arbitrary choices within flat ground explain only a small share. Optical uncertainty is substantial.

## Prediction

Historical floodway diagnostic only. No operational or forecast score changed.

## Decision

Do not change terrain or use a historical wet map in hydraulic routing. Seek independently surveyed terrain and measurement of flooded vegetation.

## Limitations

Reflectance and water flags share a sensor and atmosphere. Vegetation, illumination, turbidity, shadow and position can alter the labels. They are not three independent field surveys.

The use of later winters means these estimates cannot establish forecast skill or operating conditions at New Hope.

## Reproduction

Follow README.md in tools/validation/delta_flood_lift_20261230. Fetch the station and image windows, then run verify.py offline. The complete acquisition cache remains outside the repository. The numerical replay matched all seven result files.

## Record history

- 2026-12-30 · Registered after observing the 3.89 m plateau and the sensitivity to arbitrary terrain ties. Reflectance, historical tie resolution and new contrasts had not been retrieved or assessed.
- 2026-12-30 · Completed the registered study and repeated the shared diagnostics offline. All 1,042 count checks passed. No operating assumptions changed.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/delta-flood-flats-20261230.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/delta-flood-flats-20261230.json)
