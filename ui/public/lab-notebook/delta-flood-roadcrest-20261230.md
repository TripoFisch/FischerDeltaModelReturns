# Does a surveyed downstream road profile explain overflow onset better than a flat crest?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/delta-flood-roadcrest-20261230.html) · Bay-Delta water pathways · 2026-12-30 · completed

A terrain-shaped crest improved some split estimates but degraded water level and failed to recover the observed overflow width.

## Question

Does natural cross-slope variation across the broad western crossing reproduce the flood widths, velocities and flow shares?

## Method

Compare a constant-width law against a terrain-weighted overflow path with a measured and an inferred loss coefficient, challenge with shifted profiles, and condition only on total discharge at prediction.

## Measured

Measure branch flow, width and gauge error under full season exclusions. Check constant-slope and shared-head limits and reject if a nearby unrelated transect does equally well.

## Results

Using the envelope of the downstream profiles with low terrain clipped at the tenth percentile reduced split error from 22.78 to 20.27 m³/s against the earlier rating. Gauge error rose from 7.44 to about 9.3 cm. Overflow width error was about 1,100 m.

The clipped section 175 m south missed by 21.68 m³/s and 11.4 cm. A control 175 m north missed by 23.42 m³/s and 8.3 cm. The effective flat-width rule missed by 23.50 m³/s and 8.4 cm.

Treating the lowest point of the downstream envelope as the opening produced only a narrow strip of modeled water. Its fitted flow law still missed width by about 1,606 m and speed by 4.16 m/s.

## Physics

Relative cross-slope relief can open different widths as head rises. A discharge coefficient can compensate for the wrong wetted area while leaving physically implausible velocities.

## Prediction

Development diagnostic with observed hydraulic inputs. No forecast, independent production benchmark or competitor was scored.

## Decision

Reject the terrain crest law. Require simultaneous width, hydraulic level and velocity support before interpreting a fitted multiplier as a physical loss.

## Limitations

The effective multipliers combine unresolved shape, stage reference, submergence and drag. The downstream band was derived from previous terrain work and is not a surveyed roadway.

Only seven paired measurements were available. Branch speeds are based on approach area, which need not coincide with the section where the crew measured speed.

## Reproduction

Use the offline steps in tools/validation/delta_flood_transects_20261230/README.md. The replay requires the previously checked Woodland field, terrain and map caches. Eight numerical reports were reproduced byte for byte.

## Record history

- 2026-12-30 · Registered after finding a 2,220 m flat surface at the station but just 60 m of it 175 m south. The downstream location came from earlier terrain checks, not flood error optimization.
- 2026-12-30 · Completed the registered comparison and repeated the offline checks. All eight result files reproduced. No operational configuration or issued forecast changed.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/delta-flood-roadcrest-20261230.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/delta-flood-roadcrest-20261230.json)
