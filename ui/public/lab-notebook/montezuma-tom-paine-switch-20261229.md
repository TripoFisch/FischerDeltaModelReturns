# Did a remote branch change which pumps were on?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/montezuma-tom-paine-switch-20261229.html) · Suisun Marsh · 2026-12-29 · completed

The 319 µS/cm October jump came from a remote change in withdrawal commands. The same nominal split did not switch those commands in August or November.

## Question

Can four stage-based withdrawal rules at Tom Paine explain the distant salt discrepancy?

## Method

Inspect the actual rule and series metadata. Compare the control and split with native decisions, then interchange just the four applied withdrawal schedules if one of them changed.

## Measured

First threshold crossing, controls and cell histories, all-station differences and numerical budgets.

## Results

All six full control and split replays reproduced their original field arrays exactly. The October stage at the upper end of channel 185 reached 1.99858 versus 2.00055 ft, a 0.60 mm difference across the 2 ft shutoff. Commands first diverged 72 h 30 min before launch. Three nonzero controls differed on 484 five-minute steps. The fourth withdrawal stayed zero.

Transport saw a change 75 h 10 min before launch because internal time subdivision also affects step-mean withdrawals. At 153 h 30 min after launch the station difference peaked at +318.664 µS/cm. The reporting blend contributed +316.117 from the terminal node and +2.547 from the first cell.

Holding the four commands to the undivided run reduced the station peak to 0.022 µS/cm, removing 99.993%. Imposing the split schedule on the undivided geometry restored +318.661 at the same time. Replacing only the first changed command left +318.660. All runs passed budget checks.

In August and November no commands changed. Peak station differences were only 0.037 and 0.006 µS/cm. The largest remaining October difference anywhere with the controls fixed was 0.914 µS/cm, still above the 0.1 numerical identity limit.

## Physics

A threshold near the computed low water can amplify a very small difference in stage. This establishes a causal path inside the model. It cannot verify whether those diversions were operating in the field.

## Prediction

These are internal comparisons on equal clocks. The control swaps use future simulated decisions and cannot qualify a forecast.

## Decision

Keep the original forcing for comparisons. Test the gate equation, operating levels and station location separately. The split still fails identity.

## Limitations

The fixed schedule is an attribution control. It knows events unavailable at issue and cannot be a forecasting candidate.

## Reproduction

Run tp_switch.py inputs. For October 3 run tp_switch.py oct03 with pbase, pbranch, pfixed, preverse and pfirst in order, then tp_switch_score.py oct03 full. For aug19 and nov02 run tp_profile.py with pbase and pbranch followed by tp_switch_score.py CASE pilot. Use node197_cases.check_archive on each base and split output against icurr and itwin.

## Record history

- 2026-12-29 · Registered before inspecting the new numerical results.
- 2026-12-29 · Reciprocal controls and independent dates distinguish the October threshold cascade from persistent numerical differences.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/montezuma-tom-paine-switch-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/montezuma-tom-paine-switch-20261229.json)
