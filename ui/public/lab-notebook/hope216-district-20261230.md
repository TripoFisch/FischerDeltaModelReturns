# Are the wet margins inside the real reclamation district?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/hope216-district-20261230.html) · Bay-Delta water pathways · 2026-12-30 · completed

The county boundary identifies omitted ground. Only part of that ground shows clear, temporary wetting.

## Question

Does mapped New Hope contain low fields that flooded in 1986 but lie beyond the current computational extent?

## Method

Look up a published state or county district boundary for RD 348, New Hope Tract, and the historical levee failure. Prefer the line or polygon from a managing agency. Do not substitute an arbitrary bounding rectangle or name alone. Compare area and membership of all three local survey checkpoints, failure and the mapped block. A district boundary alone cannot decide whether a parcel actually floods.

Where independently mapped, cross-check missing terrain against a clear dry view before the flood, the 21 March inundation and the 24 May recession. Keep a paired dry-to-wet-to-dry requirement, report unknown support separately. Exclude permanent water on the dry observations and compare the same footprint inside and outside the modeled cells.

Test an alternative connected extent using only low adjacent land reachable without crossing a high sill on the current elevation map. Use the earlier inferred 21 March stage with plus or minus 0.20 m sensitivity. Test four- and eight-neighbour contact and keep unsupported heights out. Geometry discovered after the event can only diagnose.

## Measured

Report net omitted flood area and terrain checks. Consider a revised footprint only if a mapped district and earlier plus later imagery independently agree about any omitted connected land. No aperture, pump or volume can be added automatically.

## Results

The district polygon covers 39.76 km². It contains all 3,024 active centres and the three nearby survey sites. The reported breach lies 28.6 m inside the administrative boundary. Seven 30 m pixel centres are in the model outside this polygon.

Of 10,540 pixels inside the district but outside the model, 10,175 have four clear observations. Only 308 were dry in both autumn 1985 controls, wet on 21 March 1986 and dry again on 24 May. Their nominal area is 0.277 km².

On supported terrain, 197 pixels followed that sequence. Four-face access at 1.712 m recovered 80 with 18 false water labels. Diagonal access found the same 80 but added three errors. Lowering or raising the level by 20 cm produced 71 or 82 matches and 5 or 37 false alarms.

The secondary district service returned no feature at the same seed. The corrected block projection gives 33,653 image pixel centres, consistent with the model area to within 0.4 percent.

## Physics

Some low ground beyond the original edge can hold water. Neither an administrative line nor one water flag proves hydraulic access.

## Prediction

The image date used to recover stage also supplies the margin test. No later image was forecast by this comparison.

## Decision

Test four-face access on later views and debit any added fringe water from a single defined budget.

## Limitations

A district is an administrative unit. Railway embankment failure and post-flood levee repairs alter present-day connectivity. No protected events, operating decisions, held-out stations or cross-model forecasts.

The district includes unsupported and permanent water. Treating the entire polygon as active terrain would substantially overstate hydraulic area.

## Reproduction

Use the separate survey and event archives described in the field guide, with the earlier event, partition and optical data beside each other. Pin the input versions and use the listed Python environment.

From the repository root run python -B tools/validation/hope216_geometry_20261230/verify216.py SURVEY_CACHE EVENT_CACHE with network access disabled. The verifier replays the unchanged controls and checks all study results.

## Record history

- 2026-12-30 · Registered 2026-12-30T15:23:34.243587+00:00 before examining new evidence.
- 2026-12-30 · Completed 2026-12-30T15:41:43.648839+00:00. The common offline replay verified the source and results against preserved inputs. No operational change.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/hope216-district-20261230.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/hope216-district-20261230.json)
