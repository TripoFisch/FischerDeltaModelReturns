# Can slow replacement by open Bay water protect the tidal edge from inland warming?

Can a background reservoir inferred from local water moderate a heat-budget forecast without prescribing an observed ocean temperature?

## Design

Use the same dynamic heat budget and the same single-site time cutoffs as the energy trial. Add linear exchange with an external water temperature fixed at the prelaunch mean of the 14-day history after removing cycles. Use a 72 h replacement time. This proxy represents unobserved surrounding water. Keep it finite and separate from observed tidal advection.

Two alternatives use the initial temperature and the 168 h relaxation control, respectively, as a moving reservoir instead of the fortnight mean. A fourth shifts the replacement rate in time with the absolute derivative of the predicted fitted tidal signal. Use the mean rate multiplied by 0.5 plus half the absolute derivative divided by its 14-day forecast average. Without resolved oscillations use the fixed rate. No observed future tide or temperature. Compare with zero exchange, a mixture with the 48-hour baseline and the pre-existing air controls.

Integrate each update using the exact heat and replacement factors. Check constant equilibrium, perfect isolation, limiting exchange-only response and signed cumulative heat closure to floating precision. Include an independent synthetic time-step refinement and report volume-mean conservation in an optional finite external reservoir with five times the slab thermal capacity, carrying the equal and opposite exchange and no atmospheric heat. Compare to its isolated version. Keep infinite and finite reservoirs distinct.

## Evidence and decision

The primary 72 h fixed-mean comparison needs better 14-day and week-two paired error than the zero-exchange slab and existing best pooled control in each family and each season. Reject improvements depending on one forecast, shifting by over 0.1°C in a single site/issue, or sensitive to mask or gauge phase. Alternatives are exploratory.

## Calendar and protection

Research-only extension using Sturgeon 2.1.3 and one CPU with a 3 GiB limit on the local Proxmox guest. Use 1 November to 13 December 2016 and 1 March to 12 April 2017, no 2025 or protected field dates, no C97, model or release writes. The Alviso and GEFS records were previously examined. Keep the first trial there separate from Alameda and San Francisco, where thermal observations remain unseen until a method file and decision are frozen. This is a reconstruction using a retrospective weather model. It cannot establish an issued forecast win.

## Limits

A harmonic temperature change can reflect daily heating as well as transport. The rate proxy cannot measure discharge or establish which water entered through a particular channel.
