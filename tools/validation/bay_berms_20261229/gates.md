# Alviso structures and a measured flap gate

## Which pond?

Near 37.43461° N, 122.01937° W we found a 5.36 km² discrepancy between mapped water and the original Bay mesh. The [2018 US Fish and Wildlife Service report](https://www.southbayrestoration.org/sites/default/files/documents/4-10-2019_4110769_u.s._fish_and_wildlife_service_-_2018_annual_self-monitoring_report_.pdf#page=18) labels the connected A5/A7/A8 complex and its structures. This reading is consistent with the earlier [aerial study](../bay_rims_20261229/air.md) and the mapped footprint. The map alone cannot establish the operation of each gate, which side of a levee is wet at low tide or the total storage.

The [coverage audit](ownership.json) found no modeled Delta channel inside this patch. Of 1,497 centers on the earlier 60 m grid, 1,493 had a bed estimate but no connection to the modeled open water, while four lacked bed support. Some additional links and storage controls could be important here. Directly flooding the entire polygon would be unjustified.

## A different gate with a direct survey

The [USGS report on PONDCALC](https://pubs.usgs.gov/sir/2007/5005/pdf/sir_2007-5005.pdf#page=13) provides a historical experiment at **pond A3W**, a separate site with three 48-inch flap-gated pipes. The [2005 operations report](https://www.southbayrestoration.org/sites/default/files/documents/alviso_2005_self-monitoring_rpt.pdf#page=79) provides context. The [USFWS report](https://www.southbayrestoration.org/sites/default/files/documents/4-10-2019_4110769_u.s._fish_and_wildlife_service_-_2018_annual_self-monitoring_report_.pdf#page=14) describes later replacement in 2015. A3W cannot supply a current setting or law for the A8 notch.

USGS reports 10 May 2005 observations at 07:59–08:39 and 10:12–12:47 PST, with an instrument gap. The acoustic Doppler survey was about 12 feet inside the pond. Figure 5 reports observed total discharge divided by three. Its head is pond water elevation minus elevation inside the trash rack on the receiving side. That level can differ from the open slough. Both source levels used the same datum. No time was assigned to an individual marker. No missing discharge was filled.

The [digitization audit](markers.json) recovered 27 distinct vector diamonds with 26 distinct heads from 0.125 to 2.461 ft. Nine lie below 0.63 ft. We compared the instrument markers with the corresponding model squares and the independently implemented source equation. The maximum axis tick residual was 0.00025 ft horizontally and 0.013 ft³/s vertically. The approximate marker radius is 0.044 ft by 1.54 ft³/s. These bounds describe reading a plot. Instrument and cross-section uncertainties are additional.

## Which pressure response fits?

We passed SI inputs to the compiled Sturgeon gate interface. Positive outflow through a full pipe at coefficient C is C A √(2gH), with pipe area A, gravity g and measured head difference H. A circular-segment calculation checked the wetted area with a gap at the pipe crown. Reverse flow is disabled. The compiled [gate device](../../../crates/fdmr-math/src/saint_venant/gate.rs) and a held-level Saint-Venant case were checked separately. The baseline coefficient 0.65 is a research reference here. It is not a claim about actual settings at this pond.

| Comparison | RMS error per pipe, ft³/s |
|---|---:|
| Full pipe, C = 0.65 | 20.27 |
| 1 inch unfilled | 19.94 |
| 3 inches unfilled | 18.62 |
| 6 inches unfilled | 15.87 |
| Trained full-pipe constant | 13.17 |
| Hinge only | 14.36 |
| High-head resistance only | 12.23 |
| Combined response with fitted amplitude | 7.00 |
| Add the two loss terms, fixed ideal amplitude | 6.40 |
| Add the two losses, 3 inches unfilled | 6.37 |
| USGS equation fitted on the same survey | 5.06 |

The [first study](pipe.json) compares the unfilled alternatives before deciding whether to vary resistance. The head-dependent arms fit on all but one occupied 0.25 ft head band and predict that band. Every observation is held out once. Wider and offset bands, omitted points and marker perturbations measure sensitivity. The reported USGS equation was developed with the same survey, so it is context only.

The combined empirical amplitude hits its limit. A [second experiment](losses.json) fixed the leading coefficient at one and divided the ideal discharge by √[1 + (x/H)² + H/d]. The two positive scales x and d represent increasing opening at low head and additional resistance as discharge rises. The scales are estimated only from the other head bands, on a logarithmic grid from 0.01 to 10 ft. This reduced error by 51% versus a trained constant and about 8.6% versus the combined amplitude fit. A hard opening threshold and multiplying the two response factors failed to clear both comparisons.

The data support testing variable losses at similar structures. They do not identify hinge moment, downstream depth, exact air gap or the separate rack loss. Holding out a range within a single survey cannot substitute for transfer to a new gate. The [independent physical model test](../bay_calcasieu_20261229/README.md) subsequently rejected using gate height alone to transfer the equation. No production parameter was changed.
