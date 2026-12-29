# Does moving water through separate canal mouths help the full Delta simulation?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/montezuma-discovery-coupled-20261229.html) · Suisun Marsh · 2026-12-29 · completed

Separating Discovery Bay’s two residential waterways improved the western tide on all six dates, lowering mean error by about 11%. Eastern sensor placement, nearby salt and regional checks prevent adoption.

## Question

Do physically traced entrances and separate storage help in the coupled model without compromising the rest of the Delta?

## Method

Use an isolated build with controlled momentum rows and two separate storage configurations. Reproduce the original numerical controls first and check paired tide and conductivity over multiple issues.

## Measured

Approach momentum and stage, shared and separate storage, near-field and network EC, balances, operation sensitivity and comparator performance.

## Results

In the isolated build the analytical step, sign and reversal, zero-length and derivative checks passed. October controls reproduced the existing equations and the prior minimum-rule simulation exactly. We ran 16 October 3 configurations and carried three through five more dates. All 30 minimum-rule or revised runs passed the water and entrance checks. The maximum new port residual was below 0.00000061 m and reconstructed local storage error was below 2.1 × 10⁻¹¹ of the reference volume. The three new November 19 runs each subdivided once. Solver CPU time for the minimum and revised cases ranged from 78 to 190 seconds.

Giving the western arm 66.4% of storage, keeping the original combined return allowance and separating the two basins reduced centered level error at western DBD on every date. The mean fell from 0.3208 to 0.2847 ft. Including the traced acceleration term gave 0.2846. Median absolute lag fell from 32.5 to 26.0 and 25.0 minutes. The median amplitude error rose from 0.0899 to 0.0934 and 0.1147 ft.

With DBI represented at the outside edge, its error fell from 0.2975 to 0.2954 and 0.2935 ft. Error in the difference between gauges fell from 0.0809 to 0.0717 and 0.0753 ft. The comparison at the projected DBI location disagreed. DBI error there worsened from 0.2547 to 0.2823 ft with both alternatives. Each lost over 5% in all six full periods there. The two 50 m location challenges and the inside edge retained serious losses. The projected gauge difference improved despite those individual losses.

In the original undivided basin, adding approach inertia alone reduced the exterior DBI error to 0.2952 ft but increased the exterior difference error to 0.0830. Projected DBI changed to 0.2551. None of the three options passed every gauge support. The alternative lower western fraction and unrestricted two-way transfers did not qualify for the same six-date challenge.

Across 26 nearby conductivity comparisons the mean error moved from 75.77 to 75.89 and 75.93 µS/cm with the separate basins, and 75.79 with inertia alone. November 2 at Victoria Island worsened 6.10% and 5.61% in the first two days under the split alternatives. VCU also worsened above 5% on days three through five. The inertia-only version avoided these lead losses but improved just 115 of 233 complete comparisons.

Mean regional conductivity error was 433.925 µS/cm originally, 433.910 and 433.932 with the two basin splits and 433.849 with inertia alone. All four beat holding at 96 of 231 station periods. On the same 21 conditional DSM2 QUAL comparisons all four won 14. Their respective average errors were 853.079, 852.908, 852.907 and 853.087 µS/cm against 859.409 for QUAL.

## Physics

The mapped arms and repeatable western improvement support resolving different pathways. DBI is offset from the simplified approach. The velocity profile, hidden pumps and hydraulic capacities have not been measured. The new entrance response also changed operating decisions elsewhere. The broad differences cannot all be attributed to the port equations.

## Prediction

The western result survives hourly and outlier checks, while the eastern answer depends on where the model samples Indian Slough. Nearby conductivity fails to improve. A tiny change in the watershed average cannot resolve those failures.

## Decision

Retain the current network. Prioritize measured approach sections and independent operation logs. No option passed the location and salt criteria required to consider adoption, so the additional ordering prerequisite was not invoked.

## Limitations

The mapped body proportions remain hypotheses about volume. Western tide and district pump operations are unmeasured. These are historical conditional runs.

The local Discovery Bay solver patch and its build and execution sources stay in the offline research archive. The public record includes the methods, numerical checks, result tables and digests. A complete rebuild requires the matching archived build.

## Reproduction

With the locally archived implementation, run discovery_inlet_build.py once with the offline source and existing numerical controls. Run discovery_inlet.py CASE ARM for the keys in discovery-physical-screen.json excluding the four prior aliases. Add the five remaining dates for branchdrytotal, branchmobiletotal and rline.

Run discovery_coupled_review.py with an output stem, comma-separated dates and the new arms from the corresponding screen file. Use dates oct03,aug19,nov02,sep03,oct18,nov19 for discovery-complete and discovery-inertia-full. Run node_recheck.py network discovery-transfer branchdrytotal branchmobiletotal and node_recheck.py network discovery-inertia-transfer rline. Compare only matching gauge support definitions.

## Record history

- 2026-12-29 · Registered before inspecting the new numerical results.
- 2026-12-29 · Completed 31 coupled simulations with independent observations and kept all failed position and lead comparisons.
- 2026-12-29 · Separated the offline implementation from the public evidence. The model and the result tables are unchanged.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/montezuma-discovery-coupled-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/montezuma-discovery-coupled-20261229.json)
