# Can using the actual meter positions explain the Steamboat timing loss?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/steamboat-projection-20261231.html) · Forecast scoring · 2026-12-31 · completed

Moving the comparison to the three catalog positions did not explain the larger Steamboat error. At the operator position the linked experiment still missed timing by an average of 46 minutes on the main twice-daily tide, versus 39 minutes for its simpler control.

## Question

Does the reported flow penalty survive when Sturgeon, the paired geometry, the surveyed marsh alternative and DSM2 are compared at the same agency locations?

## Method

Check six unchanged source launches. Recover every original midpoint across ten sites in Sturgeon and matched DSM2. Recompute the paired split and the coupled Ryer and mapped wetland development case with the same inputs. Verify exact budgets and fingerprints, then seal all 24 projections.

On each branch retain the midpoint and evaluate the three documented gauge locations on both the hydraulic and aerial lines. Use the operator location as principal. Apply identical endpoint interpolation and measurement masks. Compare errors, directional conflicts, stage after removing mean offsets, tidal amplitude and timing. Repeat leaving out one supported date at a time.

## Measured

Flow root mean square error in m³/s, raw level offset and mean-removed stage error in metres, strong-sign conflicts and twice-daily amplitude and timing. Later support and the earlier control period are reported separately.

## Results

On 2,667 eligible later Steamboat flow readings the linked experiment had an error of 44.34 m³/s at the operator location. The original Sturgeon gave 41.84, the matched DSM2 41.90 and the simpler paired geometry 41.75. The old linked midpoint gave 44.37. No agency placement reversed this loss.

Only October 3 and November 19 supported later Steamboat flow scoring. On October 3 the simpler and linked errors were 23.60 and 27.37 m³/s. On November 19 they were 54.24 and 56.53. At the operator position the linked tidal timing mismatch over these two starts rose from 39.00 to 46.13 minutes relative to the simpler split.

On 5,266 later Sutter observations the linked error was 28.99 m³/s. Original Sturgeon gave 47.93 and DSM2 47.89. The simpler split gave 34.58. Strong-current sign conflicts fell from 546 for the simpler split to 233 for the linked case, but the linked absolute timing difference increased from 50.80 to 53.04 minutes.

The later linked case improved mean-removed stage at all ten stations against original Sturgeon and discharge at five. The discharge losses were at SSS, SDC, GSS, GES and DLC. In the earlier pair, Steamboat flow error was 24.14 m³/s against 19.43 for original Sturgeon.

## Physics

Position matters, but even moving the Steamboat comparison roughly 800 m changes the linked flow error by less than 0.04 m³/s. The exact channel-flow clock check confirmed that both primary models use the same five-minute weighting. Uncertain site elevation cannot explain a disagreement in discharge timing by itself.

## Prediction

The principal estimate for Steamboat still trails the other cases on the same readings. Sutter’s flow improvement does not establish a joint improvement. The operator coordinate is rounded, and no present field tie or gauge relocation was established.

## Decision

Reject a midpoint-only explanation. Keep the true-position comparison for sensitivity. Test channel storage and internal solver point values without changing the old benchmark.

## Limitations

Steamboat later results rest on just two supported starts. Omitting one leaves a single date. Both dates had already been examined at the old midpoint. The temperature, sediment and salinity models are outside this experiment.

The mapped Prospect activation dates remain unresolved, especially in the earlier pair. Several station-coordinate estimates lie near the bank. Timing uses absolute fitted harmonic differences and cannot prove clock error or the onset time of any individual event.

## Reproduction

Follow reproduction.md. Run branch_projection.py with each original, paired and coupled group, then grade_projection.py and verify_projection.py. The paired and coupled replays require the same active solver and development archives used for ryer-sections.

## Record history

- 2026-12-31 · Registered the protocol before opening new results.
- 2026-12-31 · Reject a midpoint-only explanation. Keep the true-position comparison for sensitivity. Test channel storage and internal solver point values without changing the old benchmark.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/steamboat-projection-20261231.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/steamboat-projection-20261231.json)
