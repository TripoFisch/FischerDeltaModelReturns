# Sturgeon 2.1.0

25 December 2026 · [Live viewer](https://tripofisch.com/sturgeon/) · [Scorecard](https://tripofisch.com/sturgeon/#section-bakeoff-release) · [Lab notebook](https://tripofisch.com/sturgeon/lab-notebook/sturgeon-210-salt-fronts-and-shoreline-surge-20261225.html)

This release records the nine-region model and 18 rounds of validation as a reproducible checkpoint. The public scorecard has **18 green, 8 amber and 0 red** results. Each grade covers the specific comparison described on its row.

## Viewer and forecasts

- River paths follow mapped bends while preserving the distances used by the solver. Tidal joins handle reversed channel directions. Updated routing reconnects the Dutch shelf, corrects river entries and keeps mesh and river motion consistent during playback.
- The Columbia, lower Mississippi and Zeeland work includes fixes for friction, channel placement and barrier behavior. A shoreline can still differ from the hydraulic geometry. The viewer reports unsupported geometry.
- Newark Bay now counts the fairway and lateral shoals once. The revised fairway occupies 10.332 km² of the 15.8 km² footprint and the remaining 5.468 km² supplies lateral storage.
- Puget Sound publishes separate one-, two- and three-hour water-level estimates at Seattle, Tacoma and Bremerton. The estimates use fresh gauge data. They do not replace the circulation fields.
- Prior published forecast cycles keep their original release and source fingerprint. Each region updates on its own schedule.

## Historical replays

[The eighteenth review](../tools/validation/scorecard_20261225/eighteenth/README.md) compares the accepted replays against the final three experiments.

| Site | Result | Release decision |
| --- | --- | --- |
| Rotterdam | The false ten-minute drop shrank from 716 to 62 mg/L. On 28 independent tides, peak error rose from 755 to 776 mg/L. | Keep the earlier middle-layer replay. |
| Benicia | After the peak, deep conductivity RMSE fell from 2,815 to 1,787 µS/cm. Final-day bias rose from +522 to +1,105 µS/cm. | Keep the existing replay. |
| Keansburg | The finest shoreline grid was 32.4 cm low and 12 minutes early. Only 201 of 421 readings were available. | Keep the existing storm model. |

Experimental face openings, fixed-depth reconstruction, local dispersion and shoreline wave tests are available for research. Running a historical comparison does not enable it on the live service.

## Packages and verification

Use the [GitHub release](https://github.com/TripoFisch/FischerDeltaModelReturns/releases/tag/v2.1.0) for archives and SHA-256 checksums. The source tree contains the Rust workspace, Python runner, Svelte viewer, region definitions, model documentation, lab notebook and reviewed benchmark results. The interactive reports run locally in a browser. Start with the [installation guide](../runner/README.md) for the full service. Large basemaps, external solvers and live forecast data are separate.

To check the stored verdicts without downloading forecasts, run the following from the source root with Python 3.14 and assertions enabled.

```
python tools/validation/scorecard_20261225/eighteenth/verify18.py
```

For full replay instructions, see [methods and dependencies](../tools/validation/scorecard_20261225/eighteenth/methods.md) and the [selection history](../tools/validation/scorecard_20261225/eighteenth/selection.md). The evidence includes unsuccessful trials.

Sturgeon is an educational water model. Use official services for navigation, public safety and emergency decisions.
