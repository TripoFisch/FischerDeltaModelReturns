# Does Holland Cut's sediment pulse start locally or arrive with the current?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/delta-holland-mud-20261230.html) · Bay-Delta water pathways · 2026-12-30 · completed

The simulated tide stirs up more sediment than Holland Cut's optical readings suggest. Three channels feeding junction 102 explain much of the difference in the replay. Slower release helped Holland Cut on three dates and hurt Rio Vista each time.

## Question

Does the Holland Cut bed produce the extra variation in modeled sediment, or does it arrive from upstream and downstream?

## Method

Reuse the three open sediment replays starting October 18, November 2 and November 19. Verify that the original solver gives the same concentrations as before. Keep flow and the initial amount of sediment fixed. Allow erosion on Holland Cut, elsewhere, both or neither while retaining settling. Also pause both settling and erosion locally or everywhere.

Compare three possible changes across all channels. Divide the bed into two types using the erosion thresholds of two Delta core sites, allow the two types to draw from one common supply, or limit release by the time water takes to mix vertically. The fractions for the two types reflect sample counts. Actual areas are unknown.

Compare each replay to measured turbidity converted to estimated sediment with the existing regional relationships. Keep every eligible observation, including extremes. Remove each matched 25-hour mean to test short changes separately. Restore erosion in both possible orders to account for effects the two paths have on each other.

## Measured

Match 17,745 quarter-hours at five sites across 14 supported site-periods. At Holland Cut there are 3,892 observations. Of these, 3,682 have sufficient neighbors for the 37 complete blocks. Compare with the last available reading and separately account for the sediment entering and leaving the bed in each five-minute step.

A trial must lower both mean absolute and root mean square error and improve short fluctuations on each Holland Cut date. It must also improve the five-site scores overall and for both weeks, with no individual site-period losing over one percent on either measure.

## Results

Holland Cut's modeled swings around the 25-hour mean were 1.11, 1.47 and 1.65 mg/L compared with 0.39, 0.72 and 0.35 in the field estimates. The main tidal component was 159 to 251 minutes late. The observed component was weak, especially on the last start. The model actually varied less than the observations from quarter to quarter.

Of the extra squared error around those means when erosion resumed, 88% came from erosion elsewhere and 12% from Holland Cut. These are shares of a simulated error. They cannot tell us how much mud traveled from each place.

Slower release reduced Holland Cut's root mean square error from 1.80, 3.77 and 3.12 to 1.72, 3.64 and 3.00 mg/L. Holding the latest reading still did much better at 0.56, 0.82 and 0.51. The two patch trials lost ground at seven and six site-periods respectively.

Mean absolute error across five gauges fell from 3.502 to 3.467 mg/L with slower release. Rio Vista's mean absolute errors increased by 1.6%, 1.7% and 4.9%. At Mallard Island, the 8.7% gain on November 2 gave way to a 6.7% loss on November 19.

The two entrances had opposite effects. In a separate check with the Holland Cut bed working normally, preventing erosion just on channels 120, 121 and 264 at junction 102 reduced Holland Cut's root mean square error by 47%, 54% and 68%. The simulated tidal pulse still came 167 to 247 minutes late. This artificial test lost to holding the latest reading at Holland Cut and worsened three site-periods elsewhere by over one percent.

## Physics

The local bed accounts for substantial change in 15 minutes. The excessive tidal swings depend heavily on transported material and its subsequent return from the bed.

## Prediction

A slower return of sediment helped the five-site average and Holland Cut, yet missed four station safeguards. None of the three trials passed.

## Decision

Keep the current settings. Separate channels 120, 121 and 264 at junction 102 in the next experiment. Track the Franks Tract opening separately. Check whether their bed material, shallow storage and returning water support the large simulated releases. Seek paired water samples before changing the model.

## Limitations

Turbidity is measured at one point. Converting it to concentration depends on the suspended material and the regional calibration. No direct samples confirmed this proxy here. Gauge spikes stayed in the comparison. Weak optical cycles make phase differences uncertain.

Retrospective archives can include corrections made after issue. The first two periods cover 14 days and the last covers 332 hours. Four other starts lacked the sediment inputs. Old River at Highway 4 lacks the first period and much of the second. The dates and gauges share flows and cannot establish independent forecast skill.

Earlier water accounting found a separate return from Franks Tract at junction 102. The switches here target erosion on channels. The material exchanged through that opening remains unresolved.

## Reproduction

Recreate the trusted water archives and historical CDEC cache from the earlier clock study. Use the guide to run the eight mechanical and observation checks, then reproduce the 42 conservative runs, the paired scores and figure. Every run shares its date's original starting state.

Fresh runs of the October control, the November 2 slow release and the November 19 three-channel intervention exactly reproduced their arrays and mass accounts. The saved scores and chart also regenerated exactly.

## Record history

- 2026-12-30 · Registered the observation checks, erosion controls and evaluation criteria after the earlier clock result and before examining any new outcomes.
- 2026-12-30 · After six controls indicated that other channels mattered, registered a separate split by proximity and by entrance before running those four sensitivity checks.
- 2026-12-30 · The entrance effects had opposite signs. Registered a final exploratory comparison against the fully active Holland bed without changing the original candidate tests.
- 2026-12-30 · Completed 42 replays. The largest relative sediment budget discrepancy was below five parts per billion. No operational change.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/delta-holland-mud-20261230.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/delta-holland-mud-20261230.json)
