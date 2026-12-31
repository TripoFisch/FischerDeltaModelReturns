# Can a deep channel keep a shallow bay in step with the tide?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/bay-exchange-boxes-20261231.html) · Bay and coastal interfaces · 2026-12-31 · completed

The tidal exchange calculation got the direction of China Camp's water movement mostly right, but mixed too much heat and salt into the shallows. At both measured salt stations, correcting incoming water helped most.

## Question

How well do simple water balances explain changing shallow-water conditions after the source forecast ends?

## Method

Split connected native mesh triangles into shallow and deep water by the same depth rule around each Bay gauge. Integrate wet volumes and both directions of edge flow. Test prism filling, opposing flows and a minimum adjustment of currents to match both volume changes.

Build eleven daily numerical restarts from 19–29 December 2026 using only earlier raw NOAA quality and two-hour current and water level fields. Test the last 20 forecast source hours separately, then freeze the actual extension from 1–14 January at 11 locations.

After the first losses, test previous station readings as a constraint on incoming water, limits on missing heat and a local freshwater hypothesis. Then test ordered return from newly flooded areas and a separate older-report sensitivity at the two salt stations.

## Measured

Compare volume and tracer closure, temperature and salinity error against held-out numerical fields and independent stations, and missed or extra thermal-window indications. Use a separate depth diagnostic at China Camp. Keep forecast clocks and the delayed sensor tests separate.

## Results

The 5 km China Camp patch includes a 34.4 km² shoal and 21.9 km² of deeper water. The projected currents needed a 1.95% adjustment of total gross transport. Repeating the prior tide gave the correct direction of volume change on 177 of 185 clear rises and falls under a uniform-rise assumption.

Despite closing the volume and content budgets, the projected exchange missed by 2.54°C and 8.53 psu across 274 China Camp readings. Holding the initial node missed by 1.22°C and 8.06 psu. All three initial mechanisms failed the station tests.

Earlier measured salt brought China Camp's exchange error to 1.97 psu. Repeating the tide on the same adjustment was closer at 1.92. A separate delayed-feed check gave 0.81 and 0.73 psu respectively at Pier 15. The local freshwater alternative would have required 3,546–4,702 m³/s against a whole-Delta index of 125–447 m³/s on those dates.

Returning recently flooded water first and limiting immediate mixing improved temperature at eight of ten sites compared with the original adjusted exchange. At China Camp the error fell from 2.03 to 1.66°C but still missed the control. The projected and return trials each gave 152 extra thermal indications there.

## Physics

Volume conservation and the direction of tidal motion have support. Perfect mixing and the amount of salt and heat supplied to the shoal remain weak.

## Prediction

A source adjustment helped both salt stations. The station controls and thermal-window errors ruled out promoting any of these physical alternatives.

## Decision

Retain the forecasts as independent trials. Test incoming salinity and front timing before adding more mixing, and measure heat transfer independently.

## Limitations

Earlier restarts are numerical replays, with a maximum lead of 284 hours. Their original issue times cannot be independently established. The separate prospective source extension remains locked for later measurement.

Only two stations supplied salt. Pier 15 required older published measurements and interpolation between predictions to match its reporting clock. One depth sensor cannot measure volume over a whole shoal.

Overlapping local patches cannot be combined directly. Beldon Landing lacked sufficient depth contrast. Collinsville's 8 km patch required excessive transport adjustment.

## Reproduction

Run the public checks and the numerical replay described in the study notes. All four private forecast archives and four score files reproduced in memory. Use the original locked files for future evaluation.

## Record history

- 2026-12-31 · Registered storage, counterflow and projected exchange before calculating predictions or scores.
- 2026-12-31 · Sealed all restarts and the forward cases. Registered a separate clock check for the second salinity station before examining errors.
- 2026-12-31 · Registered the subsequent supply correction, residual heat and freshwater diagnostic after the initial failures.
- 2026-12-31 · The first freshwater output indexed the wrong array axis, producing an extra score column. Rejected that file and corrected the box and tracer indexing. Added a method count check at both ends before rerunning the same hypotheses.
- 2026-12-31 · Registered reversible shore storage, immediate counterflow return and a separate delayed-feed check before scoring them.
- 2026-12-31 · Corrected an initial dimension check in the global tracer bound and a missing-reading shape in the delayed-station scorer. All four forecast archives and three score files then reproduced exactly. Registered a measured tide-volume sensitivity.
- 2026-12-31 · Completed the historical and numerical tests, the measured depth check and an exact isolated replay. Retained the real forward extension for later scoring without any change to operations.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/bay-exchange-boxes-20261231.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/bay-exchange-boxes-20261231.json)
