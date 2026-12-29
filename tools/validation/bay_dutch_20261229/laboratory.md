# How well did the physical comparisons transfer?

## Six pairs at the completed barrier

The best estimate depends on the two points between which head was measured. At field scale, a multiplier of 1 was as well supported as the direction-specific values in this small comparison. The field midpoints and physical model have a mean absolute gap of 0.0267. Both a fixed 1.0 and the mean of the six laboratory coefficients have a gap of 0.0250.

| Location | Field date, 1986 | Ebb physical | Ebb field | Flood physical | Flood field |
| --- | --- | ---: | ---: | ---: | ---: |
| Roompot | 21 September | 1.00 | 1.05 | 1.00 | 0.99 |
| Schaar | 26 May | 0.98 | 1.01 | 1.02 | 0.97 |
| Hammen | 21 May | 1.02 | 1.01–1.04 | 0.99 | 0.96–0.99 |

The laboratory values all lie within 10% of their field midpoints. This tolerance is of the same order as reported uncertainty. Only two lie inside the displayed intervals themselves. A literal 0.82 would miss all six intervals even with 15% tolerance. That comparison is only a warning. In a coarse network 0.82 can represent missing approach losses and storage, and correcting it independently can hurt the tide, as happened [in the native replays](zeeland.md).

[Campaign sources and head definitions](archives.md) · [Completion plan](dutch-completion-plan.md) · [All coefficients, sensitivities and scores](completion.json)

## Tidal storage changes the pressure difference at the inlet

![Measured and modeled response by direction](aperture.png)

When a mouth narrows, water can build up on one side. The driving head changes through the tide. At the smallest measured ebb opening, around 16,300 m², the physical peak still reached about 69% of the original peak. A constant head calculation gives about 20%. A storage calculation captures much of that missing response, although it overestimates this ebb.

The table gives mean absolute errors in peak discharge divided by the corresponding pre-project peak. At 0.04, the discrepancy is four percentage points of the pre-project peak. The final column gives the calculated pre-project water exchanged over one half tide in millions of cubic metres. The published field context is about 1,230 million m³. The direct panel has 13 observations and the stage derivative panel has 12. Columns by direction restrict the calculation to direct observations.

| Mechanism | Direct | Stage rate | Ebb | Flood | Reference volume |
| --- | ---: | ---: | ---: | ---: | ---: |
| Fixed head | 0.304 | 0.268 | 0.277 | 0.336 | — |
| Storage | 0.047 | 0.054 | 0.057 | 0.034 | 1014 |
| Storage and inertia | 0.055 | 0.050 | 0.065 | 0.042 | 1191 |
| Storage, inertia and bed drag | 0.050 | 0.057 | 0.060 | 0.038 | 1172 |
| OS4 and storage | 0.043 | 0.042 | 0.058 | 0.025 | 1014 |
| OS4 with inertia and bed drag | 0.043 | 0.039 | 0.062 | 0.020 | 1192 |
| OS4 with incremental opening loss | 0.039 | 0.029 | 0.055 | 0.020 | 1208 |
| Full area sensitivity | 0.034 | 0.039 | 0.040 | 0.026 | 1455 |
| Post-project area sensitivity | 0.059 | 0.063 | 0.069 | 0.048 | 974 |
| Half length | 0.040 | 0.043 | 0.051 | 0.027 | 1103 |
| Double length | 0.034 | 0.040 | 0.045 | 0.021 | 1213 |
| Neap range | 0.058 | 0.063 | 0.067 | 0.046 | 969 |
| Spring range | 0.046 | 0.053 | 0.057 | 0.033 | 1291 |
| Incremental opening loss | 0.051 | 0.058 | 0.061 | 0.039 | 1177 |

The realistic tide shape matters most on flood. Using the OS4 shape and incremental opening resistance reduced the flood discrepancy to 0.020. Ebb remained at 0.055, and just 3 of 13 direct results fell within our reading envelope. A full-basin sensitivity happens to reduce the overall direct score further but pushes the original exchange up to about 1,455 million m³. That trade-off rules out choosing storage from the smallest plotted residual.

The midpoint continuity residual stayed below 0.00001 m³ per final cycle. Energy closure was within 2 × 10⁻¹³ of total drag work. Doubling resolution changed the reported ratios by less than 0.0001 in the primary comparison. The same broad contrast survives normalizing at 90,000 or 100,000 m², differing astronomical ranges and removing the one flagged point. The absolute performance of individual cases is sensitive to tide and geometry. The mechanism is informative but an exact tank reproduction still needs the real run cards, aperture definition and compartment history.

[Original question](dutch-aperture-plan.md) · [Fixed method, parameters and reading precision](aperture-contract.md) · [All comparison points and results](aperture.json) · [Source locations](archives.md)

## Rotterdam, 22 June 1974

![Six inland stations and the entrance reference](europoort.png)

The lunar semidiurnal tide repeats in about 12 hours and 25 minutes. The field square and model circle at each gauge give the mean level, amplitude and phase of that component. Columns two and three below are signed physical minus measured differences. The last three columns give RMS level errors in centimetres for the reconstructed mean plus lunar tide. Each station gets equal weight. A positive time difference is a later physical tide. Hoek is the reference and is excluded from the inland average.

| Site | Amplitude difference, cm | Lag difference, min | Physical, cm | Relative propagation, cm | Carry Hoek inland, cm |
| --- | ---: | ---: | ---: | ---: | ---: |
| Hoek van Holland | 3.7 | -4.1 | 4.1 | — | — |
| Maassluis | -3.1 | -0.4 | 2.2 | 5.4 | 19.4 |
| Vlaardingen | -1.0 | 3.7 | 2.7 | 5.0 | 30.0 |
| Rotterdam | 0.7 | 3.9 | 3.8 | 7.1 | 40.9 |
| Krimpen aan den IJssel | 2.0 | 8.8 | 5.0 | 7.6 | 51.8 |
| Krimpen aan de Lek | 4.9 | 7.9 | 5.9 | 7.7 | 57.6 |
| Spijkenisse | -1.9 | 3.9 | 2.4 | 6.0 | 32.7 |

Across the six inland sites the mean absolute amplitude discrepancy was **2.26 cm** and the mean absolute timing discrepancy **4.78 minutes**. Average harmonic RMS error was **2.94 cm** for the tide alone. Including the average stage difference raises this to **3.70 cm**. The field observations at Hoek carried inland unchanged give **38.74 cm**. Taking the model's relative propagation and anchoring to observed Hoek gives **6.46 cm**. The unmodified tank can benefit from compensating entrance and interior errors.

In our reading sensitivity, the full-level RMS bounds averaged 0.43–8.40 cm for the physical tank and 32.62–44.90 cm for carrying the mouth inland. That comparison survives mark-reading ambiguity. Forcing uncertainty is larger than this chart-reading test captures. Neither these reconstructed harmonics nor the modern Eastern Scheldt cases can establish performance on 1974 surge, salinity or issued forecasts.

[Registered plan](dutch-europoort-plan.md) · [Axis calibration and agency spread](europoort-contract.md) · [Ratios and intervals for every station](europoort.json) · [Return to study](README.md)
