# Meter currents, from Martinez to Oakland

Can a short velocity record recover current motion by borrowing a tide calculated from older level gauges? A good stage prediction is insufficient by itself. Flow can turn across an approach, and the same level can occur during flood and ebb. This test compares the **east and north velocity components together**. Errors use centimetres per second. The vector error is the square root of the mean squared length of the velocity difference. A comparison of speed alone would miss direction.

The original [meter plan](strait-meter-plan.md) keeps a 35-day velocity record and fits only the astronomical frequencies resolvable on it. The fixed 12-hour relaxation of the 72-hour mean residual carries the earlier measured drift. The [stage transfer trial](strait-jet-plan.md) reconstructs a pair of earlier tidal curves at the exact current reading times. The two levels and their local rates of change represent the stage gradient and the rate of filling or draining. Remove the portion already represented by the basic harmonics before fitting the remaining terms. Neither future measured velocities nor recent inland stage measurements enter this calculation.

* **Martinez.** Use the Martinez and Port Chicago level wave. This meter faces sideways. Its nominal NOAA prediction is labelled Benicia Bridge at the same coordinates. The reported range along its beam cannot verify depth.
* **Southampton Shoal.** Use the tide from San Francisco to Richmond.
* **Oakland Outer and Inner Harbor.** Use the San Francisco and Alameda levels at each. Distinct fits preserve each approach’s local velocity.
* **Golden Gate.** The PORTS entry here is prediction-only. No score.

The [second family of trials](strait-crossflow-plan.md) adds pressure and area asymmetry to a broader velocity basis, or fits a common motion plus shear on two bins. These are velocity estimates at points. A complete cross-section is still needed to compute discharge. [Shoreline checks](shore.md) and the [nominal support audit](transfer-support.json) record installation and placement.

## At the measured stations

Each date starts at 09 UTC. The meter history ends at least one hour earlier. The data stay on one native minute per hour. A measurement a few minutes after 09 UTC belongs to hour one. Bin 4 is the primary downward-looking comparison. The second bin is a distinct depth panel at the same three moorings. At Martinez the primary is the instrument's sixteenth range bin. At least 70% of a window’s hours must match. Missing scores stay missing.

## 2023

| Site and bin | Starts | Pairs | Control | Wider tidal fit | Mixed | Asymmetry | NOAA | Depth |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Martinez current · 16 | 14 | 4700 | 17.80 | 15.17 | 13.79 | 12.61 | 20.06 | Nominal |
| Southampton Shoal · 4 | 0 | 0 | — | — | — | — | — | — |
| Oakland Outer · 4 | 0 | 0 | — | — | — | — | — | — |
| Oakland Inner · 4 | 14 | 4683 | 12.43 | 11.12 | 10.32 | 10.02 | 13.65 | Nominal |
| Southampton Shoal · 2 | 0 | 0 | — | — | — | — | — | — |
| Oakland Outer · 2 | 0 | 0 | — | — | — | — | — | — |
| Oakland Inner · 2 | 14 | 4683 | 14.31 | 12.77 | 11.58 | 10.90 | 14.83 | Nominal |

Mean absolute vector error and signed bias along the documented flood direction use the same rows. Wrong-way fractions use only readings above 10 cm/s in magnitude along the flood axis. Positive bias favors flooding.

| Site and bin | Mixed absolute | Flood bias | Active pairs | Control wrong | Mixed wrong | NOAA wrong |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Martinez current · 16 | 11.45 | 0.37 | 4327 | 1.6% | 1.1% | 0.9% |
| Oakland Inner · 4 | 8.83 | 1.02 | 4124 | 0.7% | 0.3% | 0.8% |
| Oakland Inner · 2 | 9.70 | 0.12 | 4206 | 0.5% | 0.4% | 1.1% |

[All current errors](develop-vectors.json), [alternative and two-depth errors](develop-coupled.json), [decision checks](develop-current-gates.json) and [support](develop-support.json).

## 2024

| Site and bin | Starts | Pairs | Control | Wider tidal fit | Mixed | Asymmetry | NOAA | Depth |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Martinez current · 16 | 54 | 17974 | 17.54 | 16.11 | 14.35 | 13.24 | 14.63 | Nominal |
| Southampton Shoal · 4 | 75 | 24664 | 13.33 | 12.79 | 11.82 | 11.50 | 15.80 | Matched |
| Oakland Outer · 4 | 28 | 8986 | 13.75 | 12.68 | 12.48 | 12.07 | 13.20 | Nominal |
| Oakland Inner · 4 | 75 | 24106 | 16.22 | 15.33 | 14.68 | 14.78 | 16.40 | Matched |
| Southampton Shoal · 2 | 75 | 24664 | 13.51 | 12.99 | 11.84 | 11.48 | 15.62 | Matched |
| Oakland Outer · 2 | 28 | 8986 | 14.89 | 14.48 | 13.96 | 14.27 | 14.89 | Matched |
| Oakland Inner · 2 | 75 | 24106 | 16.05 | 15.29 | 14.09 | 14.76 | 16.91 | Matched |

Mean absolute vector error and signed bias along the documented flood direction use the same rows. Wrong-way fractions use only readings above 10 cm/s in magnitude along the flood axis. Positive bias favors flooding.

| Site and bin | Mixed absolute | Flood bias | Active pairs | Control wrong | Mixed wrong | NOAA wrong |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Martinez current · 16 | 11.80 | -0.34 | 16419 | 2.3% | 1.5% | 1.7% |
| Southampton Shoal · 4 | 10.13 | 0.30 | 21788 | 1.9% | 1.2% | 1.7% |
| Oakland Outer · 4 | 10.87 | -0.02 | 6890 | 2.6% | 2.5% | 3.1% |
| Oakland Inner · 4 | 11.72 | 0.59 | 21692 | 2.2% | 1.1% | 1.9% |
| Southampton Shoal · 2 | 10.25 | -0.14 | 21789 | 1.3% | 0.8% | 0.8% |
| Oakland Outer · 2 | 12.12 | 0.27 | 6746 | 2.3% | 2.3% | 2.3% |
| Oakland Inner · 2 | 12.07 | 0.01 | 21041 | 1.7% | 0.6% | 1.1% |

[All current errors](transfer-vectors.json), [alternative and two-depth errors](transfer-coupled.json), [decision checks](transfer-current-gates.json) and [support](transfer-support.json).

## Which changes carried across years?

Use equal station weights, with the primary bin only. The development record provided complete 14-day comparisons at just Martinez and Oakland Inner. The transfer record supported all four. Scores below keep the available comparison set for each year and horizon. The current decision checks use a fixed common station set across the required bands. The second-bin panel and the paired shear check are separate.

| Method | 2023 all | First 48 h | Week 2 | Pass | 2024 all | First 48 h | Week 2 | Pass |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Astronomical correction | 15.11 | 13.40 | 13.96 | No | 15.22 | 14.59 | 15.44 | No |
| Wider tidal fit | 13.15 | 11.57 | 12.64 | Yes | 14.23 | 13.40 | 14.38 | Yes |
| Wider with shorter drift | 13.15 | 11.58 | 12.64 | Yes | 14.22 | 13.39 | 14.38 | Yes |
| Stage and filling only | 14.96 | 14.04 | 13.95 | No | 16.20 | 16.15 | 16.17 | No |
| Stage and asymmetry only | 14.23 | 13.04 | 12.96 | No | 14.80 | 14.63 | 14.79 | No |
| Original plus stage transfer | 12.05 | 11.25 | 11.32 | Yes | 13.34 | 12.81 | 13.50 | Yes |
| Wider plus stage transfer | 11.83 | 10.51 | 11.11 | No | 13.05 | 12.40 | 13.12 | Yes |
| Pressure and area rates | 12.67 | 10.84 | 11.90 | No | 13.43 | 12.74 | 13.52 | Yes |
| Asymmetry on wider fit | 11.31 | 10.22 | 10.84 | Yes | 12.90 | 12.21 | 12.97 | Yes |

The mixed method lowered 14-day velocity RMSE from **15.11 to 12.05 cm/s** in development and from **15.21 to 13.34 cm/s** in transfer. It also cleared the checks against the wider astronomical control. The asymmetric version reached 12.90 cm/s in the latter panel. Its case for replacing the simpler mixed method fell short on development or at the second depth. Splitting shear improved on the original method but missed its mixed benchmark. Keep the simpler mixed approach as the next independent trial.

NOAA publishes predictions at these bins. A strict depth comparison is available only in the transfer period for the present deployment. Southampton and Oakland Inner support the primary comparison, with **13.25 cm/s** for the mixed method and **16.10 cm/s** for NOAA. The second-bin check adds Oakland Outer and gives **13.30 versus 15.81 cm/s**. All five of those comparisons favor the mixed method. They represent three sites. They are comparisons to published harmonics retrieved later, without certified historical issue versions.

The outer harbor’s fourth bin differs from the nominal prediction depth by about 0.99 m, outside half a bin. The side-looking meter at Martinez and all earlier deployments remain nominal. The source never supplies a measured Golden Gate current in the selected catalog entry. These exclusions are material to any public score.


### What if measurements arrive five hours late?

No supported full-period comparison of the mixed approach to the original reverses under the longer delay. Across four primary meters the later-year average error is 13.35 versus 15.23 cm/s. At the three measured second bins the mixed fit retains its advantage, by 1.68 cm/s at Southampton Shoal, 0.92 at Oakland Outer and 1.96 at Oakland Inner. The choice between the mixed and more complex quadratic alternative depends on location. At Oakland Inner in 2024 the simpler mixed version wins at both measured bins. The [current checks](transfer-current-gates.json) also retain the shorter periods, including errors when the observed direction reversed.
