# Does the Yolo flood pattern transfer to Landsat 7?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/delta-flood-drainage-20261230.html) · Bay-Delta water pathways · 2026-12-30 · completed

A second satellite confirmed that the other winters' water patterns located flooding much better than the raw ground. Waiting three days for drainage made the reconstruction worse.

## Question

Can earlier Landsat 5 observations locate water in different winters when a second camera passes over the bypass?

## Method

Pair real 2006 and 2011 flows near Woodland with Landsat 7. Transfer the earlier mapping without fitting new parameters.

## Measured

Measure missed and falsely wet ground, area error, influence of instrument gaps and each control on identical pixels.

## Results

Of 18 Landsat 7 scenes, eight were at least 65% clear and six also had measured discharge. With the entire target winter excluded from Landsat 5 training, estimated water missed 14.90% of 34,956 visible cell observations by ground alone, 13.64% with finer spill routing and 7.80% with the other winters' water frequency. Percentages weight each date equally.

The frequency approach reduced errors under all three water tests at both visibility thresholds. At 80% visibility, raw terrain missed 15.64% against the water flag and the frequency approach missed 9.13%. The independent test instrument still shared a similar optical method.

With the frequency map, direct discharge missed wet area by 4.28 percentage points, compared with 5.52 using three-day retention and 13.79 using mean area. On four dates with earlier images from that winter, direct flow missed by 5.33 points versus 25.15 for the held image.

The frequency rule improved five dates and hurt one. On the only measured clear 2011 date it missed 548 pixels versus 461 for ground.

## Physics

Historical imagery carries real information about spatial structure. The unexplained losses and gains do not establish a transfer function for water storage.

## Prediction

Historical floodway diagnostic only. No operational or forecast score changed.

## Decision

Keep the cross-instrument result as a placement control. Do not introduce a delayed drainage rule or replace a hydraulic prediction with a water mask.

## Limitations

The location estimates use other winters, including later dates for 2006. Five of six useful passes came from 2006. Optical methods can share classification errors and all dates were open for development.

Daily station flow does not measure a particular field or downstream outlet. Shared sensor timing cannot identify a pump history.

## Reproduction

Follow README.md in tools/validation/delta_flood_drainage_20261230. Fetch the station and image windows, then run verify.py offline. The complete acquisition cache remains outside the repository. The numerical replay matched all eight result files.

## Record history

- 2026-12-30 · Registered with the Landsat 5 results already known, before examining Landsat 7 scenes or calculating new scores.
- 2026-12-30 · Completed the registered study and repeated the shared diagnostics offline. All 1,531 count checks passed. No operating assumptions changed.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/delta-flood-drainage-20261230.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/delta-flood-drainage-20261230.json)
