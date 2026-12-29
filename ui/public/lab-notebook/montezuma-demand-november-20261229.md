# How did the frozen withdrawal rules fare when November instruments came back?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/montezuma-demand-november-20261229.html) · Suisun Marsh · 2026-12-29 · completed

Reinstating missing measurements exposed another failure under common fractional demand. The separate on and off relays improved this issue slightly but failed the earlier multi-date challenge.

## Question

Do the salt improvements transfer to available readings missing from the November 19 issue?

## Method

Verify the independently reconstructed frozen public station clock, distinguish each observation source and compute the original and supplemental scores side by side.

## Measured

Conductivity error, station count, missing support, paired wins and 5% vetoes, location and time-sampling sensitivity.

## Results

The November 19 issue lasts 332 hours. The original sample covered 25 of 43 stations. Later measurements added observations at 32 stations, including 17 previously missing. The combined comparison covers 42. Tom Paine went from zero to 1,328 readings, 1,199 from the later archive and 129 from public-service retrieval.

Within the unchanged 25-station mask, both original and common fractional demand averaged 655.79 µS/cm. On added measurements alone the average rose from 558.70 to 558.83. Across the combined mask it rose from 516.90 to 517.00. Do not compare the three averages as a change in skill because the sites differ.

Tom Paine error went from 475.81 to 480.06 µS/cm under the common fraction. The loss survived hourly sampling, removal of the single most influential reading, and the actual platform projection. The error rose 5.30% on days 3–5. Overlapping relays and the intake loss law also missed by more than 5% in this window. Separate fractions increased the overall error to 480.76 µS/cm.

Separate hard relays reduced local error to 474.04 µS/cm, whole-hour error from 477.21 to 475.99 and the combined average to 516.86. No station crossed the 5% loss threshold under this arm here. The two prelaunch pressure-trigger alternatives both harmed regional skill and increased the days 3–5 Tom Paine error by over 31%.

On the combined readings the original MSL and NSL errors were 1,912.40 and 1,563.83 µS/cm. The separate hard relays lowered them by 0.016 and 0.011. The common fraction changed each by less than 0.003. These controls do not explain the western errors.

## Physics

A large improvement in late-summer conditions does not establish a correct withdrawal law in November. There is no independent operation or pressure record sufficient to rank the alternatives as real pump behavior.

## Prediction

The separate relay improved this issue modestly but was worse across the primary dates. The common fraction failed another forecast horizon.

## Decision

Do not adopt any controller. Keep supplemental observations separate from the original forecast archive and from any future blinded comparison.

## Limitations

Supplemental observations became available after issue and never entered the calculation. They cannot supply missing initial conditions or persistence values.

## Reproduction

Rebuild the November 19 demand, motion and intake cases without using later observations. Supply the previously verified overlap and service archive as in november_check.py. Run tp_late.py on the frozen forecasts.

## Record history

- 2026-12-29 · Registered before inspecting the new numerical results.
- 2026-12-29 · Completed every supplemental comparison without altering initialization, original scores or the primary veto.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/montezuma-demand-november-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/montezuma-demand-november-20261229.json)
