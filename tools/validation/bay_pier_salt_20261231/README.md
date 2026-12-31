# Pier clocks, pressure and the next 24 hours of salt

**The Pier 15 pressure readings cannot tell us where in the water the salt instrument sits.** On December 1–8 the provider flagged all 192 pressure values. The pressure series varied almost exactly with air pressure. The salt and temperature series passed their own flags, and the values retrieved for this test matched the archived measurements exactly.

At Antioch and China Camp the ordinary local tide estimate beat both the archived forecast and holding the last reading. The experimental refinements did not improve both places. Retain the existing model and the separate future trials.

[First-stage plan](PLAN.md) · [Second-stage plan](SHAPE.md) · [Sensor descriptions and data sources](SOURCES.md)

## What the sensors can tell us

The [CeNCOOS SeaBird archive](https://erddap.cencoos.org/erddap/info/exploratorium-seabird/index.html) classified 165 pressure samples as failed and 27 as suspect. The correlation with local water level was −0.067. In a separate diagnostic using the [NOAA San Francisco station](https://tidesandcurrents.noaa.gov/stationhome.html?id=9414290), correlation with air pressure was 0.99991 across all 192 samples. If the reported numbers were interpreted as kilopascals they would differ from that station's air pressure by about −0.47 kPa on average. This is evidence for checking the field's provenance with the provider. It establishes neither the sensor's identity nor a replacement unit. No pressure value from this feed was used to infer depth or drive a forecast.

A [USGS report for water year 2017](https://pubs.usgs.gov/sir/2020/5064/sir20205064.pdf#page=69) documented Pier 17's sensor 1.2 m above the bed. We cannot verify a present-day height for both instruments. The [previous mesh test](../bay_front_holdout_20261231/README.md) already separated their horizontal positions without resolving the discrepancy.

The two instruments had 191 hourly pairs in this period. Requiring coverage at every tested offset left the same 187 pairs in each row. The figures are root mean square differences.

| Comparison | Salt in psu | Temperature in °C |
| --- | ---: | ---: |
| Pier 15 at 17 minutes past and Pier 17 at 15 minutes past | 0.532 | 0.340 |
| Interpolate Pier 17 to the Pier 15 clock | 0.537 | 0.339 |
| Size of the interpolation adjustment alone | 0.020 | 0.012 |

The two-minute difference is too small to explain the salt gap. Comparing with Pier 17 an hour earlier reduced the difference to 0.453 psu and 0.306°C. A scan of offsets cannot distinguish a true tidal lag from instrument timing, local mixing or chance. There was no clock correction. Perturbing Pier 17's reported conductance by the [conditional instrument sensitivity](SOURCES.md) moved the difference from 0.532 to 0.440 or 0.654 psu. These alternatives do not measure total uncertainty or identify a faulty gauge.

## Short-lead replay

The archive contained 19 releases per station starting between December 4 at 18 UTC and December 8 at 00 UTC exclusive. We preserved their issue times, publication times and holdings. Each candidate used the latest matching station history **released before the nominal forecast time**. Measurements later retrieved for the pier checks never entered the estimates. Forecast and observation timestamps had to be after actual publication and no later than 24 hours from issue. A numerical comparison requires 24 distinct measurement times. The numbers below use each time once and keep the earliest eligible forecast.

### Recent measurements

Antioch had 13 starts with observations no older than six hours. China Camp had 19. Pier 15 had none. Each instrument here reported at 15 minutes past the hour. Antioch uses regular specific conductance converted to practical salinity. The bottom sensor and the distinct on-hour diagnostic were excluded from this table. Values are root mean square errors in psu.

| Site | Times | Issued | Hold | Four tides | Extra harmonics | Prior change | Curvature | Centered shape |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Antioch | 56 | 0.524 | 0.839 | 0.288 | 0.291 | 0.925 | 0.271 | 0.355 |
| China Camp | 92 | 1.723 | 1.652 | 0.913 | 1.022 | 1.672 | 0.940 | 1.055 |

The four-tide fit uses M2, S2, K1 and O1 with the earlier daily residual when supported. Repeating the change seen on prior lunar days amplified errors. Removing the earlier tide and its centered background before repeating the remaining shape helped compared with that first attempt. The simpler four-tide estimate still did better.

We tested incoming freshwater only at Antioch, using earlier upstream measurements and the [native channel weights](../bay_front_transport_20261231/SEAM.md). Favoring earlier tides with similar upstream salt levels actually increased error from 0.932 to 0.975 psu on matched repeats. For centered shapes this increased error from 0.368 to 0.415. The earlier experiment supported upstream freshwater as a constraint on **average salt where no local sensor was used**. It did not establish that this signal selects the next tidal change at a monitored site.

Curvature ties extra oscillations to the shape and rate of the predicted tide. It improved Antioch in both lead bands. At China Camp it worsened both.

| Site | Hours from issue | Times | Issued | Four tides | Curvature |
| --- | --- | ---: | ---: | ---: | ---: |
| Antioch | 1–6 | 33 | 0.330 | 0.252 | 0.233 |
| Antioch | 7–24 | 52 | 0.542 | 0.288 | 0.271 |
| China Camp | 1–6 | 67 | 1.682 | 0.849 | 0.868 |
| China Camp | 7–24 | 87 | 1.671 | 0.890 | 0.921 |

An observed hour can have separate predictions in both lead bands. The sample counts therefore need not add to the overall counts. The second issue half at Antioch had only 21 distinct primary timestamps. It failed the support requirement. These short early-December results do not establish general forecast accuracy or a win over another organization.

### Older observations

Six Antioch releases and nine Pier 15 releases had prior station records aged six to 25 hours. The other ten Pier 15 histories were older and remained excluded. At Antioch the four-tide error was 0.286 versus 0.571 issued across 68 times. At Pier 15 it was 0.168 versus 0.598 issued across 79 readings at 17 minutes past the hour. The original releases had no eligible holding for this pier. The older records are an exploratory comparison, separate from the primary group.

**Decision.** Do not adopt the weighted or shape alternatives. The critical missing evidence is an independent issue period with more fresh local histories, and a verified contemporary mount height at each pier. Retain the earlier four-tide forecast tests and avoid vertical inference from the flagged pressure field.

## Verification and inputs

Run `python -IB tools/validation/bay_pier_salt_20261231/checks.py` for public consistency checks. The detailed comparisons in `comparison.json` and `second.json` include station, minute, age group, overlapping and distinct forecasts, split dates, lead hours, sample counts and bias. Each method list identifies the numerical columns. Holding is the additional final column on matched subsets. `issued.json` and `shape.json` identify prior receipts and private prediction digests. `support.json` and `request.json` describe the separate pressure and clock data. The second-stage score reader was corrected to reuse the original case registry. No sealed prediction changed.

The private replay uses the [earlier data layout](../bay_front_transport_20261231/README.md), with frozen station and publication databases and this checkout. Use an empty private directory. The public pressure archive can be revised. For an exact replay preserve the original private CSV and its request receipt, verify the published digest and omit the capture step. The private audit reconstructed both sets of 66 numerical series, their receipt details and all three result files. The 66 include two clocks for Antioch. No individual predictions or gauge rows are included in this study package.

```sh
cd "$ROOT/model"
V=tools/validation
P="$V/bay_pier_salt_20261231"
export PYTHONPATH="$P:$V/bay_front_transport_20261231:$V/bay_exchange_boxes_20261231:python:.:$PYTHONPATH"
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 RAYON_NUM_THREADS=1
python -BPs "$P/analog.py" "$ROOT" "$PRIVATE" || exit 1
python -IB "$P/capture.py" "$PRIVATE" || exit 1
for script in verify depth shape second audit
do
    python -BPs "$P/$script.py" "$ROOT" "$PRIVATE" || exit 1
done
```
