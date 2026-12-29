# Is a drainage correction at Tom Paine Slough tied to one chosen pair?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/montezuma-terminal-neighbors-20261229.html) · Suisun Marsh · 2026-12-29 · completed

Moving the proposed Tom Paine correction one return downstream erased the apparent improvement. Spreading uncertainty over the entire reach reduced average error but made nine lead comparisons worse by more than 5%.

## Question

Would a conservative assignment of return-water salt across nearby outlets give the same gains away from the original pair?

## Method

Hold every flow in place. Shift the test one outlet, combine the four upper inputs, and distribute uncertainty over the entire ten-node reach.

## Measured

Combined supply, tracer balances, the platform and ordinary station comparisons, sensitivity to lead day and paired site errors.

## Results

Returns at 151 through 154 each supplied a modeled 0.08495 m³/s across all six water histories. At 155 the August rates ranged from 0.216 to 0.379 m³/s. No input was negative. The 18 replays kept all water histories and original tracer step counts. Relative change in total incoming EC load was below 1.1 × 10⁻¹⁶. No conductivity sample at another station changed.

The registered station averaged 472.18 µS/cm error in five ordinary windows. Grouping 152 and 153 instead of 151 and 152 raised the error to 506.01. Combining the four upper returns gave 572.45. Both alternatives improved only one of five intervals and had 31 and 29 station-window losses over 5% respectively.

A one-neighbor uncertainty model along all ten returns reduced the ordinary station mean to 421.31 µS/cm and the platform mean from 572.82 to 454.91. The ordinary case improved four of five dates and the platform three. The later November 19 readings improved from 475.81 to 463.80 µS/cm at the registered point.

The ten-return alternative lost nine registered lead tests and 19 platform tests including the later supplement. October 18’s final day worsened from 226.50 to 291.10 µS/cm on 95 readings. The same hourly comparison went from 226.04 to 290.82. Removing the most influential reading retained a 64.67 loss and all four scale checks agreed.

Over 233 station periods the original, shifted pair, upper block and ten-return alternative gave 433.93, 434.65, 436.08 and 432.83 µS/cm mean errors. Their wins against the last reading numbered 96, 95, 94 and 96 in 231 comparisons. No matched DSM2 site changed. The Tom Paine sensor has no such direct matchup.

## Physics

The result is sensitive to where the imposed salt enters, even when assigned water volumes are identical. The numerical response does not establish the actual drain assignments, a shared pipe or a constant natural flow.

## Prediction

The original pair’s favorable average does not generalize to the nearby pair or all four upper outlets. Broader smoothing helps on average but leaves repeated large late errors.

## Decision

Retain the unmodified source records. Obtain verified drainage assignments and intake conditions before reconsidering any regrouping.

## Limitations

The older survey describes real drainage. It does not establish the present assignment of return water.

## Reproduction

After the original nested clock checks, run tp_neighbor.py CASE ARM for dzshift, dzhead, dzreflect on each of aug19, oct03, nov02, sep03, oct18 and nov19. Run tp_neighbor.py score tp-neighbor aug19 oct03 nov02 sep03 oct18 nov19. The station ratios are paired with the clock-matched tjbase case.

## Record history

- 2026-12-29 · Registered before inspecting the new numerical results.
- 2026-12-29 · Completed the three nearby source controls using all available windows. The wider blur’s mean gain did not survive individual day checks.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/montezuma-terminal-neighbors-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/montezuma-terminal-neighbors-20261229.json)
