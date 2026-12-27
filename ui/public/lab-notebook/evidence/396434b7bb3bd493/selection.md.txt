# Frozen candidates · before evaluation

Use the four South gauges and both Mallards from the [protocol](protocol.md).
The first two lists below are the South and marsh starts. The last three
numbers are the fraction of cut water in slower exchange, its relaxation
time in hours and the fraction of the bounded bank preference to apply.
These are modelling hypotheses, not surveyed dimensions.

```json
{
 "south": [
  {
   "site": "OH4",
   "source": "cdec",
   "channel": 90,
   "length_m": 10000,
   "channels": [
    84,
    85,
    86,
    88,
    89,
    90,
    91,
    92,
    94,
    95,
    96,
    97,
    101,
    102,
    104,
    105,
    106,
    107,
    108,
    111
   ]
  },
  {
   "site": "VCU",
   "source": "cdec",
   "channel": 229,
   "length_m": 15000,
   "channels": [
    135,
    136,
    137,
    138,
    139,
    140,
    141,
    142,
    143,
    144,
    145,
    146,
    226,
    227,
    228,
    229,
    230,
    231,
    147,
    148,
    149,
    150,
    151
   ]
  }
 ],
 "marsh": [
  {
   "site": "381142122015801",
   "source": "usgs",
   "channel": 489,
   "length_m": 0,
   "channels": [
    458,
    459,
    460,
    461,
    462,
    463,
    485,
    488,
    489,
    490,
    491,
    516,
    517
   ]
  }
 ],
 "cut": [
  0.5,
  6,
  1
 ]
}
```

* At Middle River the outlet of Railroad Cut carried a pulse, which the
  single mixture at junction 121 diluted before delivery to channel 144.
  Check the connection in the [DWR field report, figure 42](https://mavensnotebook.com/wp-content/uploads/2024/06/EDB-Effectiveness-Rpt_2021-2022_June2024.pdf#page=124).
  Keep the 25-hour Old River residual, extend the Victoria Canal correction
  through channels 147–151 with a 15 km decay length, and let a fraction of
  the existing water in 258 and 259 exchange with the faster flow. On a
  split, trade equal volumes between the two Middle River outlets. Leave
  both alone on reversal. Keep all the water fluxes and gauge operators.
  Tested bank routing, storage (35% for three hours and 50% for six)
  and corridor length. On the six December 5–10 starts, compared to
  identical starts without transport changes, Middle River RMSE fell
  from 14.77 to 13.67 µS/cm and centred error from 9.21 to 5.96.
  Typical short range rose from 12.50 to 16.68 (observed 34.50).
* At Rush Ranch the two approaches to the sloughs remained uncorrected
  and flushed out the starting increment. See the [station descriptions](https://cdmo.baruch.sc.edu/waf/YearlyFiles/San%20Francisco%20Bay/water%20quality/provisionalMetadata/sfbwq01-12.24m.prov.pdf#page=6).
  Start the six directly connected approach channels with the same bounded
  First Mallard correction. No extra input after launch. On December 5,
  7 and 9, long-range error at the two salinity gauges went from 1.41
  and 1.81 to 0.92 and 1.15 PSU. Extending farther raised Grizzly Bay
  error by about 7% at long range. The shorter reach cost about 3%.
  Tapering the correction over 9 km lost early skill.
* For the second start use these fixed timestamps in UTC seconds.
  Run the South change with the original seven-channel marsh start,
  and the marsh change without the South change. Recheck together
  before accepting both.

```json
{"11":1797020100,"12":1797102900,"13":1797189300,"14":1797232500,"20":1797794100,"21":1797880500,"22":1797966900,"23":1798053300,"24":1798139700,"25":1798240500}
```
