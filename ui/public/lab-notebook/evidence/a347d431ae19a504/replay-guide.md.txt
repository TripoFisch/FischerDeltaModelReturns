# Reproducing the hydrodynamic comparison

Follow the prior Bay hybrid instructions for the pinned release, native
solver, earlier research analysis routines and private packages. The
six trusted warm caches must be generated locally and verified by the
older study's receipt check. Never load another party's serialized
cache. The [gate operations guide](operations.md) gives the clocks, public
sources and first commands. Preserve the source archive and use a new
research directory. The scripts write results alongside themselves in the
research copy and use MC for temporary files. Different dates may run at
once. Keep one process per date because the cold-start cache belongs to
that date.

## Gate schedules

The drivers leave the pre-issue water untouched. From the first step
after issue the proposed control series replace only the radial
mode and two opening fractions. A positive flow points from reach 512
through the control structure toward 513. Reclamation describes this
convention in its [facility description on page A-129](https://www.usbr.gov/mp/bdo/docs/ba-appendix-a-facility-descriptions.pdf#page=129).
The named rules still decide when to open or close. Even a recorded
transition can be followed by a delay to the next solver rule update.
The separate lock can still pass flow when the radials are closed.

* **base** repeats the previous guarded calculation. Require agreement
  within 0.00001 µS/cm across all supported and unsupported predictions.
* **count** multiplies nominal flow area during a failure by the
  remaining fraction of working gates. This deliberately treats the
  original two-thirds fraction as an effective hydraulic opening.
* **mode** uses the actual seasonal mode with 0.667 of the total
  available width. It leaves failures out.
* **physical** follows both the logged seasonal mode and the actual
  number of gate panels working. Three working panels give full width.
  This is the competing interpretation of the two-thirds setting.
* **hold** gives the seasonal mode and functioning gate count at issue
  unchanged through the next two weeks. It assumes prompt observation
  of the status and uses no later operating events. The boundary
  conditions still come from historical reconstruction.
* **pac** means that an Excel timestamp was interpreted as local Pacific
  time observing daylight changes. The reference uses Pacific standard
  time all year.

The first three modified schedules rely on hindsight. These trials keep
all precipitation, river supply and other controls fixed. They cannot
estimate the effect of an alternative management policy on the rest of
the watershed. They isolate the numerical response to the logged setting.

```sh
for c in aug19 sep03 oct03 oct18 nov02 nov19
do
    python -Bu gate_cases.py "$c" base
done
python -Bu gate_cases.py aug19 count countpac mode physical physicalpac hold
for c in sep03 oct18
do
    python -Bu gate_cases.py "$c" mode modepac physical physicalpac hold
done
python -Bu gate_cases.py oct03 physical
python -Bu gate_cases.py nov02 mode physical
python -Bu gate_cases.py nov19 mode physical hold
python -Bu gate_scores.py identical
python -Bu gate_scores.py replay
python -Bu followup.py sides
```

Gate comparisons use literal equality of the three complete input
vectors before reusing a duplicate schedule. The alias table in each
summary specifies each reuse. Conditioning on a known gate schedule
creates no new competitor pair.

## How to read the evidence

Each concentration comparison is a root mean squared error (RMSE) or mean
absolute error in µS/cm on exactly matching measured times. Individual
station starts have equal weight. Seven bands include the full interval,
days 1–2, days 3–5, days 6–10, days 11–14, the second week and day 14.
At least 24 readings are required for a station in a band. Earlier
experiments excluded eight stations from the initial analysis. A
measurement at one of those stations is still a valid verification.
Holding requires a valid pre-issue observation. A missing row is no
evidence either way. Keep the three paired DSM2 QUAL starts and the
five-location sensitivity separate from the all-station benchmark.
The sensitivity excludes the less certain locations at Port Chicago
and Prisoners Point. The matched regional comparison excludes Emmaton
because the waterway position changed.

National Steel flow comes from the instantaneous five-minute
hydraulic solution at the registered station distance, every third
step. Both values and observations are converted from cubic feet
per second to m³/s. The separate integrated exchange over the
gate uses the model's conservative interval flow, not those point
readings. The archived regional discharge checks retain their original
midpoint and interpolation rules at the four established USGS sites.
Averaging water levels after removing each series' mean reduces
differences associated with reference elevation. Consecutive differences
use only adjacent supported pairs.

Each broad check includes a 5% limit on individual conductivity losses
by station and time band and requires preserving wins over holding.
It also checks whole-period and second-week relative errors on all sites
and the eight excluded sites. The four river flow checks limit the
worst discharge loss to 5% and the increase in median reversal error
to 15 minutes. The site-by-site evidence retains failures and uncertainty
alongside any improvement. These are research selection screens.
No forecast product or public station moved.
