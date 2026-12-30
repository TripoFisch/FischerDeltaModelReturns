# Do narrow levees explain the missing Yolo flood boundary?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/delta-flood-spill-20261230.html) · Bay-Delta water pathways · 2026-12-30 · completed

A finer western entry reduced wrong locations from 18.53% to 18.05%. Nearly half the terrain pixels shared one height. The remaining spatial uncertainty is much larger than the gain.

## Question

Does sharing one water surface across the floodway and adjoining land create false inundation, and can the ground alone isolate the boundary?

## Method

Use the 26 scenes and six measured matches already studied. Predict the same area as the leave-one-winter-out comparison, then place water by minimum spill elevation at 30 m or on 10 m subcells. Test source direction, blockage and observed spatial errors. No opening is fitted.

## Measured

Report terrain profiles, held winter error by side of the gauge, missing observations and controls for equal area, source edge and location.

## Results

The western half had a median modern elevation of 3.89 m against 6.79 m east of the gauge. Of 6,600 cells, 3,101 rounded to 3.89 m, including 3,009 in the west. The finer grid retained 28,733 of 59,400 at this same height.

At the fixed three-day area, fine upstream western entry missed 18.05%, compared with 18.53% from low ground first and 18.09% from the full northern edge. With a two-cell buffer the corresponding errors were 18.43%, 18.97% and 18.47%. Instantaneous flow gave the same ordering. Reversing the source to the north-east raised the primary error to 74.17%.

Against the simple ground order the finer western entry improved three of six dates, tied two and worsened 11 April 2011. Even supplying measured wet area left 16.17% disagreement. In that test changing the tie direction on centimetre terrain moved the result between 16.81% and 20.13%.

## Physics

An upstream western source is supported as a geometric hypothesis only. Agreement improves modestly in aggregate, but the ground is nearly flat at the reporting precision.

## Prediction

Historical floodway diagnostic only. No operational or forecast score changed.

## Decision

Carry the terrain check forward for better elevation data. Keep the present channel geometry and all hydraulic defaults.

## Limitations

Subcells resample a modern terrain product. Surface levelling over water can erase the earlier submerged bed. The observed step is not proof of a specific continuous levee.

Spill order approximates possible activation. A prescribed wet area can split ties. Flux, unknown structures and wetting times are not measured by this test.

## Reproduction

Follow README.md in tools/validation/delta_flood_lift_20261230. Fetch the station and image windows, then run verify.py offline. The complete acquisition cache remains outside the repository. The numerical replay matched all seven result files.

## Record history

- 2026-12-30 · Registered after the earlier cross-winter comparison showed smaller placement errors in the central half than in the broad window. No new source-edge or subcell outcomes had been computed.
- 2026-12-30 · Completed the registered study and repeated the shared diagnostics offline. All 1,042 count checks passed. No operating assumptions changed.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/delta-flood-spill-20261230.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/delta-flood-spill-20261230.json)
