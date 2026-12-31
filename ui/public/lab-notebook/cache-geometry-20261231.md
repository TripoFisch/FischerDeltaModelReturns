# Can measured channel sections explain travel time on Cache Creek?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/cache-geometry-20261231.html) · River routing · 2026-12-31 · completed

The USGS measurements support materially different channel shapes at Rumsey and Yolo. Using the fitted areas directly predicts that a wave carrying 400 m³/s travels more than twice as fast as one at 50 m³/s. That is a hypothesis to test against storms.

## Question

Can measured changes in channel area and width define a portable wave speed without tuning travel times to floods?

## Method

We checked the USGS field surveys for units, consistent velocity times area, independent dates, single-channel visits and positive measurements. We retained 44 of 52 Rumsey visits and 191 of 250 Yolo visits in the broader history. The common calibration period supplied 44 and 38 usable visits. No earlier Rumsey survey was available. Two synthetic checks covered the fits and measurement filters.

We estimated how area and width increase with flow using median slopes of log measurements across visit pairs. We checked ordinary least squares, removed individual visits and separated acoustic profiles from individual velocity readings. Gauge positions in the mapped main channel are 61,686 m apart. Integrating the average time per metre between gauges gives a diagnostic for small travelling waves.

## Measured

Area in m² and width in metres against measured discharge in m³/s, field coverage by instrument and derived travel time in hours at five discharge levels.

## Results

For each tenfold increase in flow, the fitted area grows about 3.2 times at Rumsey and 5.5 times at Yolo. The area exponents were 0.507 and 0.742. Omitting one survey gave ranges of 0.490–0.522 and 0.728–0.758. Least squares gave 0.524 and 0.763. Width exponents were 0.125 and 0.236.

At 20, 50, 100, 200 and 400 m³/s the implied transit times were 15.49, 11.07, 8.65, 6.80 and 5.38 hours. The wide-channel reference gave 14.26, 9.89, 7.49, 5.68 and 4.30 hours. Holding the mean velocities at their median-discharge values gives 37.31 hours.

The acoustic profile subset at Yolo gave an area exponent of 0.921 compared with 0.619 from individual velocity measurements. At Rumsey acoustic visits covered only 6.9 to 39.6 m³/s. Method, section and sampled flows can all influence an apparent change in shape.

## Physics

The field sections constrain wet area near each gauge. They leave the velocity and extent of the inundated floodplain between the gauges uncertain. A water parcel and a flood wave have different travel times.

## Prediction

Independent area measurements support testing nonlinear wave travel and a wider storage area during floods. Forecast performance remains unknown.

## Decision

Use the measured curves in a separate routing trial. Keep the operating model unchanged.

## Limitations

No uniform quality rating was supplied. The reported area and discharge can be derived from the same field observations. Agreement between their product and velocity is a consistency check. Survey visits differ by instrument and location. The five years used to derive these sections cannot independently validate them.

## Reproduction

Follow the survey commands in cache_archive_20261231/README.md. Check the surveys.json receipts and the mapped reach digest against geometry.json.

## Record history

- 2026-12-31 · Registered the protocol before opening new results.
- 2026-12-31 · Use the measured curves in a separate routing trial. Keep the operating model unchanged.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/cache-geometry-20261231.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/cache-geometry-20261231.json)
