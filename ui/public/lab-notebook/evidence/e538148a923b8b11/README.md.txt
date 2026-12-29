# Do separate tidal branches improve a new period?

**Yes for October 2022. The full two-period test remains incomplete.** Replaying the measured exterior tide over a survey-based network reduced the average error from 54.68 to 15.25 cm at three interior gauges. All three improved. April 2021 had no usable Marollegat measurements. We cannot report success across both periods.

The original network sent the tide through Stavenisse before it could reach Marollegat. This [survey-based replacement](../bay_zeeland_20261229/pathways.md) carries water through separate entrance channels and multiple interior paths. It uses the published opening geometry and the existing 0.82 multiplier. An earlier refinement changed the survey footprint and some reaches failed to converge. This time we kept the survey fixed while halving the distance between hydraulic sections. We tested the geometry and its numerical resolution independently.

## One choice made before viewing the gauges

The [transfer plan](scheldt-fork-plan.md) and [mechanism plan](scheldt-mechanism-plan.md) prescribed the exact dates, score rules, opening, controls and operation. The [frozen manifest](freeze.sha256) covers source, plans, [survey fingerprints](sources.json) and [eight request receipts](reserved.json). Both models and the sensitivity trials used measured Roompot Buiten throughout. Each period begins on day 1 at 00 UTC, with the first 48 hours for initialization and the next fourteen days for scores. The last clock is included once.

* **1–17 April 2021.** All 2,305 Marollegat rows carried code 99. The original loader stopped on an empty usable series. There is no valid three-site spring result. [Rijkswaterstaat defines the gap indicator and interpolated code 25](https://rijkswaterstaatdata.nl/projecten/waterwebservices-overschakeling/). See the [qualifier record](qualifiers.json) and [original decision](decision.json).
* **1–17 October 2022.** All stations had 2,017 accepted scoring clocks. Requiring both the exterior and each target to have code 00 left 2,017 at Binnen, 2,010 at Stavenisse and 2,012 at Marollegat. The prescribed surface forcing remained fixed while evaluating the stricter panel.

## How much did each part help?

The values are centimetres of water-level RMS error on the [300 s replay](models-autumn-300.json). Each station counts once in the mean. The final column applies the stricter 00 code to both instruments. This table includes diagnostic alternatives beside the fixed choice. **The historical effective area was never the candidate** for this test.

| Network and entrance | Binnen | Stavenisse | Marollegat | Mean | Strict mean |
|---|---:|---:|---:|---:|---:|
| Copy outside level | 40.192 | 54.505 | 69.971 | 54.889 | 54.910 |
| Original | 18.158 | 34.023 | 111.867 | 54.683 | 54.606 |
| Original, revised physical aperture | 19.540 | 26.284 | 109.491 | 51.772 | 51.703 |
| Original, historical effective area | 23.362 | 21.382 | 107.725 | 50.823 | 50.761 |
| Branched, original opening | 25.927 | 28.624 | 39.161 | 31.237 | 31.214 |
| **Branched, revised physical aperture** | **10.690** | **12.554** | **22.506** | **15.250** | **15.237** |
| Same survey, twice as many intervals | 10.719 | 12.543 | 22.499 | 15.254 | 15.241 |
| Branched, historical effective area | 3.834 | 6.543 | 10.479 | 6.952 | 6.950 |

Changing the opening by itself saved **2.91 cm** on the original graph and **15.99 cm** on the branched graph. Replacing the network saved **36.52 cm** at the same revised aperture. That difference includes shifts in the assigned volume, channel shape and station location. These interventions interact. They cannot be added as independent improvements. The effective area helped most during the open autumn tides. [A prior storm replay](../bay_zeeland_20261229/pia.md) showed substantial interaction with barrier closure and gate timing.

When the exterior was rising the eastern station’s RMS error fell from 102.92 to 20.12 cm. With falling exterior it fell from 117.84 to 24.10 cm. Stage direction at a distant station is an imperfect proxy for current direction.

## Reliability and limitations

The same 2019 survey produced 94 and 172 hydraulic sections. Total nominal storage below reference level remained 2,769,778,168 m³ in the tested basin. The [150 s repeat](models-autumn-150.json) produced 15.253 cm against 54.724 cm. Across the two steps, halving the section spacing changed individual station RMS by at most 0.31 mm. Halving the time step changed it by at most 0.41 mm. No modeled closure occurred during this period. At 300 s the integrated net volume residual was 0.14 m³ against an average scored tidal exchange of about 845 million m³.

We left each single day and each consecutive three-day block out once, holding the outside measurements fixed. Both control comparisons cleared every requirement on the supported period at both resolutions and time steps. The omissions share observations and are dependent checks. Neither the [decision record](decision.json) nor this sensitivity allows an unsupported season to pass.

**Decision.** Retain the geometry as a research candidate. The calculation requires the future outside water level. No operating controller, issued forecast or live region setting has changed. [Reproduce the result](reproduce.md) or inspect the [independent checks](checks.txt).
