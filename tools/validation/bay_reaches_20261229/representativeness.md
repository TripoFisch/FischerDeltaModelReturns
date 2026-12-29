# Where the gauge sits

For this diagnostic the laboratory and Bay comparisons stay separate. Use the
environment in [the guide](reproduce.md) and the original verification clocks in
[the salt study](verification.md). Use the untouched cached surveys and warm-ups.
Do not fetch revised inputs to overwrite an earlier response.

## From channel to meter

Run `python analogue.py` after the pressure calculations. New branches lacking
a corresponding original cross section can contribute at a junction but do not
receive a width rating. Width is evaluated at one representative area, so these
are geometry screens. Travel distances integrate one uninterrupted sign of
flow. The contrast screen uses channel means from the last 25 hours and a
5 percent threshold on both incoming branches. It does not resolve shear.
The indicators for three relative density contrasts assume equal layer depths
and a long-wave speed of half the square root of reduced gravity times depth.
These are sensitivity cases. No depth contrast is measured or inferred.
For the exploratory straight-channel screen require at least three sections,
supported interpolation at every section and reversal at least 10 percent of
the time. Exclude open pools touching the ends and external boundary nodes.
Compare section width variation at 5, 10 and 20 percent and report the count
of remaining reaches with at most two connections at either end.

For Hunter Cut use the
[station record](https://cdec.water.ca.gov/dynamicapp/staMeta?station_id=HUN)
and the [USDA aerial service](https://gis.wildlife.ca.gov/images/rest/services/Base_Remote_Sensing/NAIP_2022/ImageServer).
Keep the image and HTML in scratch, together with the survey acquired by
[the axis study](../bay_montezuma_20261229/axis-source.md). Include that
study on the Python path and set MC to its private reconstruction directory.
See hunter-sources.json for the precise request. At the registered coordinate
(column 660 and row 500, origin at upper left) the 2022 photograph shows the
northeastern lip of the western inlet, opening into a much wider slough.
This describes an approximate map position. It does not fix the intake depth
or its exact distance to the bank. With the source file in place, run

```sh
python hunter_source.py
python hunter_survey.py
for case in aug19 sep03 oct03 oct18 nov02 nov19
do
  python hunter.py "$case"
done
python hunter_bank.py lock
python hunter_bank.py score
```

The first retrieval time varies. Preserve the original receipt and require
matching response hashes. In the first instrument extraction check the
endpoint was incorrectly assumed to equal the last cell. The legacy operator
actually uses the junction. A separate attempt failed the full-field
identity in October until research_start was used as in seed_cloud. The
six final runs reproduce the frozen series at all 43 stations exactly.
The small two-colour calculation transports an unresolved equal-and-opposite
deviation. No water or salt is created. At most the lesser of the two inflow
shares times the source difference can be added to one half-section. The
other half loses the same amount. Concentration differences are sampled
at five minutes. A five-minute interval may span several native substeps.
Opposite-signed and zero inputs check the algebra. For an order-of-magnitude
decay, the assumed friction velocity is 5 percent of speed, and the moderate
transverse diffusivity is 0.15 times depth times friction velocity. Compare
zero and 1.0 independently. Two cell upwinding and 16 cell characteristic
advection constrain numerical sensitivity. This cannot describe momentum
exchange at a shear layer or the gradient in the receiving slough.

## Prediction controls

After [preparing the gauge histories](moving-observations.md), preserve every
untouched hydraulic clock. Run the following in a clean scratch copy.
The default six runs require no additional station downloads.

```sh
python guardpoint.py lock
python guardpoint.py assess
python guardsep.py lock
python guardsep.py assess
python displace.py
python displace_extra.py
python protect.py lock prior leastref
python protect.py assess
python partition.py guard protect
python removal.py
python -B -c 'import renewal; renewal.lock()'
python renewal_score.py
```

Use the September control reconstruction and the twotides variants first.
The outputs split by issue preserve original row order. The inputs for
defend are the dated reference, only earlier measurements, and, for some
methods, flow and volume from the archived hydraulic reconstruction. It is
a conditional analysis. The history at the held-out locations is consumed
only by the separate local readout, never by upstream salt transport.
When the latest reading is synthetically moved, retain the same targets.
The shocks applied only to the point readout do not alter the hydraulic
initial state. The drop, double and one-reading tests in the first two
studies include a smaller set of methods. The mobile baseline uses the
unprotected reading. In the joint trials, early corresponds to fast and
late to slow. Map and opposite-scale tests change the initial field only.
The missing-day control turns off the correction in the joint trials.
The additional September date lacks matched DSM2 QUAL. A small dose of
earlier data can change how Sturgeon ranks against a competitor even when
the pointwise changes are far below an assumed sensor uncertainty.

The impulse is the difference of the protected last reading and the
first reference estimate. It decays exponentially with elapsed time in
6.2103-hour units plus water travel in channel lengths, from volume turnover
at the station. The monotone reach replacement factor is an assumption.
It does not predict what fraction of a specific parcel returns on ebb.
In renewal-lead the first 96 steps are individual quarter hours. Subsequent
steps 97 to 109 are days two through fourteen. At each step the sum of error
changes divided by n gives the change over available gauges. Absolute error
at a single time and RMS error for each later day have different meanings.
Each removal in renewal-removal is made for a full protected time band.
No weights were fitted on the additional date.
