# Low-variability reaches

The three-gauge Sacramento start plus the full gated reach passed the
historical tests but still won only six primary comparisons against the
last reading. Test several connected reaches on the frozen comparisons.

* Liberty Island including the channel to the west and the Cache
  junction (397, 398, 407–409) with the existing 399–405. A common
  starting offset reduced training error 20.1%.
* Include channel 17 with the upstream channels 1–10 at Mossdale.
  Apply a common offset to that reach, leaving Vernalis forcing
  intact. Error fell 2.4% in development.
* Emmaton extended through 434 and 435 with the usual 10 km
  distance scale, ending before 436. Development error fell 7.9%.
* Turner Cut with only 25–27 on the river side and 172. The wider
  reach helped locally but hurt Middle River. Do not use Middle River
  to initialize any trial.

Screen these together. Isolate failures by reach. Include the core
changes (Grizzly Bay, the northern river group and the gated channel)
in a full new calculation with any successful additions before
changing the public solver. Keep all earlier tolerances.
