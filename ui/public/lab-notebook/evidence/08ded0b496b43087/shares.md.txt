# Three approximate contributions at one thermometer

The moving offset improved all seven dates over the raw corrected forecast but still lost on three warm starts against holding. This test asks whether to cap the slow change by local heat exchange and admit replacement water separately. Use exactly the [contrast study](contrast.md) clock, matched support, eligibility, reference comparisons, fading from holding for 25 hours, statistical safeguards and development status. Also report a comparison to the moving offset. Require five wins and an improvement when dropping any date against that adjustment as well. Use the weather-supported horizon only.

Compute the mean of 100 successive forecast quarters, centre it in time, and hold the first and last complete means at the edges. Call the change of this slow mean from the first window x under CL and y under C. Both forecasts use the same early water correction. All fast variations are CL minus its slow mean. The weather agreement discount, borrowed from [the earlier study](../delta_temp_cycles_20261230/delta-temperature-agreement.md), is x²/(x²+(x−y)²), zero at 0/0. Let a be the past measured mean plus CL fast variation. Let b be a plus x times the discount.

The passive fraction u traces water at issue. Let t be the paired pulse sensitivity and m be the smaller of t and u. Bound both to [0,1], record their discrepancy if t exceeds u. Thermal sensitivity need not equal passive water fraction. These are heuristic weights that cannot indicate the true heat received by each parcel.

* Primary. Blend m times a, (u−m) times b and (1−u) times C. This assigns the full discounted slow change only to original water whose initial temperature signal has been lost.
* Alternative one. Relax the heat limit by assigning b to all original water, C to the remaining fraction.
* Alternative two. Use b throughout the record irrespective of replacement. This is the local forecast with matched initial water and no tags.

Each alternative fades from the held reading to this entire mixture. Use no site switches and no post-issue measurements as inputs. Do not treat simulated labels or these mixtures as a new heat balance.
