# Does the Discovery Bay one-way constraint also stabilize a split channel 477?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/montezuma-node-valve-20261229.html) · Suisun Marsh · 2026-12-29 · completed

A different way to solve the same one-way opening equation prevented the remote pump flip on all six dates. It barely changed regional accuracy.

## Question

Can a constraint treatment previously checked at Liberty Island eliminate the different remote perturbation without hiding an incorrect valve root?

## Method

Apply the earlier minimum, norm and head formulations to untouched and equivalently partitioned waterways. Verify the endpoints, active control law and root signs, and recheck broad forecast scores.

## Measured

Numerical reproducibility, signed hydraulic residuals, endpoint conductance, water, withdrawals, salt exposure and performance across eligible dates.

## Results

The signed root and derivative test passed in the private build. On October 3 the norm form left 41 prohibited flows on each layout. The head-based alternative and the preselected minimum form both passed the local checks.

Both branch orderings passed the practical identity limits on all six starts with the minimum form. Across twelve comparisons peak conductivity differences stayed below 0.00101 µS/cm. All twelve still missed the stricter 0.00001 µS/cm target. None changed the applied pump commands or violated the opening law. November 19 still required one retry. No other undivided case needed a retry.

Against readings across 233 station and start pairs, the mean of the individual conductivity root mean square errors moved from 433.925 to 433.928 µS/cm. The five closest gauges had 26 pairs, moving from 75.7663 to 75.7659. Both configurations beat holding the last observation at 96 of 231 pairs.

Against DSM2 QUAL on the same 21 comparisons, both had 14 wins. The error moved from 853.0790 to 853.0789 µS/cm against 859.4089 for DSM2. Several small differences failed the strict lead-band checks. The broad water tests passed.

## Physics

The minimum formulation keeps an entrance closed under adverse head without allowing a tiny sign change to select an unstable root. This supports solving a specified one-way law. Whether that law describes Discovery Bay remains a separate physical question.

## Prediction

The numerical repair was effective on the paired controls. Conductivity skill was essentially unchanged across the field network, with a small deterioration in the regional average.

## Decision

Retain the minimum formulation in the research comparisons. Reject the norm alternative. Require real entrance evidence and independent field performance before changing the model.

## Limitations

The model's directed opening remains an explicit assumption. Its equation cannot prove an actual check valve exists.

## Reproduction

Build in the isolated offline tree with node197_build.py and its archived patch. Use node197_cases.py with case and arm, nbase then nbaset on August 19, October 3 and November 2. On the other three dates use node197_extra.py for nbase. Each t suffix adds the equivalent divided channel.

Run node197_cases.py with each case and vmin, vmint and vminswap, and both layouts for vnorm and vhead on October 3. Run node_recheck.py valve. Produce the network score with node_recheck.py network inlet-metrics vmin oopen ototal after both entrance tests.

## Record history

- 2026-12-29 · Registered before inspecting the new numerical results.
- 2026-12-29 · Completed both equivalent layouts across all six starts and rejected the norm form. The regional comparison did not support promotion.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/montezuma-node-valve-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/montezuma-node-valve-20261229.json)
