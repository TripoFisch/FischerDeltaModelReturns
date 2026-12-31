# Freeport stage and the height of the gauge zero

Nearly all the striking Freeport offset in the [earlier fork replay](../fork_stage_offsets_20261231/reproduction.md) is consistent with comparing the model to a different elevation reference. That is a strong reason to check the observation record before adjusting river physics. The exact historical feed still needs its own verified datum and date range.

## External checks

The [USGS station report for 11447650](https://www.waterboards.ca.gov/waterrights/water_issues/programs/bay_delta/california_waterfix/exhibits/docs/CSPA%20et%20al/aqua_45.pdf#page=1) identifies a zero 100 feet below NGVD29. The [Delta Conveyance Design and Construction Authority memorandum](https://dcdca.org/wp-content/uploads/2022/07/006-CE-A-Riv-Hydrologic-Criteria-for-Intake-Sizing-TM.pdf#page=5), sections 3.1.1.2 and 3.1.1.3, gives a further +2.477 feet at FPT to put the elevation on NAVD88. The same document treats SDC as already on NAVD88. The [Delta configuration](../../../regions/sf-bay-delta/flood_stages.toml) states NAVD88. See the [station identity study](../freeport_metadata_20261231/evidence.md) for the mapping to FPT. A horizontal reference such as NAD83 does not establish the gauge zero.

If the observations are local Freeport stage in feet, their NAVD88 elevation in metres is (stage − 100 + 2.477) × 0.3048. In the historical paired summaries both quantities were already in metres, so the correction to the observation is −29.7250104 m. Add 29.7250104 m to each signed model-minus-observation residual. We used no fitted offsets in this comparison. Ryer Ferry requires its own evidence.

## What changes

RMS errors in centimetres for the 5,306 pairs across the four later starts are shown below. The earlier fit is the common empirical offset from August 19 and September 3. Subtracting 100 feet alone omits the difference between the two national height references.

| Run | Remove 100 feet only | Full published conversion | Earlier fit |
| --- | ---: | ---: | ---: |
| Sturgeon | 69.19 | 22.39 | 20.46 |
| DSM2 | 69.19 | 22.38 | 20.45 |
| Prospect split | 68.80 | 22.54 | 20.40 |
| Linked network | 67.59 | 23.02 | 20.23 |

The choice of reference reverses the conclusion about the two network alternatives. Reductions of a few millimetres using fitted offsets cannot establish more accurate absolute water levels. The three supply changes helped Freeport under this reference check, but their [multi-station flow tests](../freeport_transition_20261231/reproduction.md) failed. No reference or supply change is applied to a live comparison here.

## Reproduction

Run these commands from this directory with the two linked study tables unchanged.

```sh
python -m pytest -q test_vertical_ref.py
python vertical_ref.py NEW_FOLDER
```

The calculation preserves the variance of the paired residuals and replaces their mean with the mean after subtracting the fixed observation shift. It verifies the earlier empirical correction and independent weighted means. The reference table retains the original columns including week-specific checks. In changes.csv, a positive number means lower RMS error in metres than the better of the two controls after the same datum treatment. The all column includes all later starts and each dated column omits one. A method must win all five comparisons. SDC must be unchanged.
