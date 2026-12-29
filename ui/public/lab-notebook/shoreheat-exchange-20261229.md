# Can slow replacement by open Bay water protect the tidal edge from inland warming?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/shoreheat-exchange-20261229.html) · Water temperature from tidal creek to coastal inlet · 2026-12-29 · completed

Thermal exchange reduced slough error, but the best alternative still missed an individual launch by nearly a degree more than the baseline.

## Question

Can a background reservoir inferred from local water moderate a heat-budget forecast without prescribing an observed ocean temperature?

## Method

Use the same dynamic heat budget and the same single-site time cutoffs as the energy trial. Add linear exchange with an external water temperature fixed at the prelaunch mean of the 14-day history after removing cycles. Use a 72 h replacement time. This proxy represents unobserved surrounding water. Keep it finite and separate from observed tidal advection.

Two alternatives use the initial temperature and the 168 h relaxation control, respectively, as a moving reservoir instead of the fortnight mean. A fourth shifts the replacement rate in time with the absolute derivative of the predicted fitted tidal signal. Use the mean rate multiplied by 0.5 plus half the absolute derivative divided by its 14-day forecast average. Without resolved oscillations use the fixed rate. No observed future tide or temperature. Compare with zero exchange, a mixture with the 48-hour baseline and the pre-existing air controls.

Integrate each update using the exact heat and replacement factors. Check constant equilibrium, perfect isolation, limiting exchange-only response and signed cumulative heat closure to floating precision. Include an independent synthetic time-step refinement and report volume-mean conservation in an optional finite external reservoir with five times the slab thermal capacity, carrying the equal and opposite exchange and no atmospheric heat. Compare to its isolated version. Keep infinite and finite reservoirs distinct.

## Measured

The primary 72 h fixed-mean comparison needs better 14-day and week-two paired error than the zero-exchange slab and existing best pooled control in each family and each season. Reject improvements depending on one forecast, shifting by over 0.1°C in a single site/issue, or sensitive to mask or gauge phase. Alternatives are exploratory.

## Results

A 72-hour exchange toward the prior fortnight mean lowered error from 2.638 to 1.327°C over 10,699 slough readings. The best older control scored 2.160°C.

A tidal rate proxy gave 1.328°C. A finite surrounding reservoir gave 1.466°C. The alternative with the one-week fading initial anomaly gave 1.282°C. It improved six of eight comparisons. The November 29 main slough error rose from 0.869 to 1.865°C.

The latter alternative reduced cumulative cold exposure error by 708 degree-hours but raised warm exposure error by 82. Every instantaneous and integrated heat accounting check was within 7 × 10⁻¹²°C of the stated balance.

## Physics

Exchange can buffer unrealistic response to local surface flux. The fitted temperature of surrounding water is a proxy, with no independent evidence of its replacement rate.

## Prediction

The strongest local alternative gained about 41% on aggregate over the best prior control. Individual and exposure gates failed.

## Decision

Keep the exchange mechanism under study. Carry the highest-ranked alternative unchanged into the independent pier measurement test.

## Limitations

A harmonic temperature change can reflect daily heating as well as transport. The rate proxy cannot measure discharge or establish which water entered through a particular channel.

A station hindcast cannot authorize an operational change. No deployment.

## Reproduction

Run quickcheck.py for the compact numerical audit, then use the linked replay guide for the complete computation. The input index distinguishes historical publications, station files and code identities.

## Record history

- 2026-12-29 · Registered hypotheses, calendar and acceptance rules before the calculation.
- 2026-12-29 · Keep the exchange mechanism under study. Carry the highest-ranked alternative unchanged into the independent pier measurement test.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/shoreheat-exchange-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/shoreheat-exchange-20261229.json)
