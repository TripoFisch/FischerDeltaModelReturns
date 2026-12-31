# Reach order fixed before estimating lags

Use the following monitored pairs, upstream to downstream, based on reach identity and station order in the regional routing configuration. The forecaster requires both members of a pair from the same issued cycle. Do not jump between neighboring parallel waterways.

* Sacramento, Red Bluff → Colusa → below Wilkins Slough → Verona → Freeport.
* Cache Creek, Rumsey → Yolo.
* Feather River, Gridley → Boyd’s Landing.
* San Joaquin, Newman → Crows Landing → Vernalis.
* Delta, Sacramento River above the Delta Cross Channel → below Georgiana Slough. Diversions and flow reversals make this a stress test. Do not assume flow conservation between these sites.
* Meuse, Venlo → Megen. Nederrijn / Lek, Driel → Hagestein.
* Passaic, Pine Brook → Little Falls.

Declare missing forecasts, including previously uncovered locations. The Columbia and Puget Sound have one eligible discharge gauge each, insufficient for a travel-time pair. Use recorded timestamps in UTC and hourly interpolation only across gaps of at most two hours in the training history. Compare all three hypotheses on the same targets and preserve the original model prediction when an issue lacks support.
