# Why Emmaton's salt peak comes early

At Emmaton, the instrument sits near the left bank of Horseshoe Bend where it opens into the Sacramento River. The six historical replays miss the observed lunar salt peak by a median **1.62 hours**. The median error in its amplitude is **392 µS/cm**. A more precise map reference for the pier helped by less than one second in timing. Moving the hypothetical mount five metres downstream erased the apparent gain in every full-period replay.

The more consequential geographic question remains open. The last quarter of the branch widens into the main river. Previous closed-bank sections stop before the pier. A new geometric partition puts the pier substantially farther from the outlet **in terms of water volume**. The [geometry study](#where-does-the-side-channel-end) has a reproducible survey. Its effect on prediction has not been tested.

There is a larger salt-supply problem. The control beats holding the last reading on only **two of six** full Emmaton windows. On the first three starts it is too salty by 221, 557 and 824 µS/cm on average. None of the tested changes addresses biases of that size. See [station and regional errors](scores.md) and the [separate daylight-saving check](clock.md).

These are six previously examined development windows, not issued forecasts. The archived DSM2 QUAL record matches three of them. The water series, external drivers, issue-time constraints and gauge set stayed fixed. No model or website was deployed.

## The station, the depth and the clock

The [field review](field.md) and [elevation checks](aug19-inventory.json) place the old and updated pins on the same wet bank. The bottom elevations are −5.76 m and −6.22 m NAVD88 in the 10 m terrain grid. The point moved 1.584 m upstream in the model's hydraulic coordinates. An older alternative reference over land near the pier has elevation +1.30 m. It is unsuitable as a permanently submerged sampling point.

The fixed program pairs a quarter-hour CDEC series with six days of separately reported upper and lower daily summary statistics. For each day we ask whether its minimum, average and maximum are **all three** closer to the upper values. Both midnight conventions have 96 values on all six days. The UTC labels of the underlying readings never change.

| UTC day boundary | Include first midnight | Include last midnight |
| --- | ---: | ---: |
| 07 UTC, daylight time | 6 of 6 | 6 of 6 |
| 08 UTC, fixed standard time | 5 of 6 | 2 of 6 |

That supports an upper record, but leaves clock sensitivity. The CDEC data and report summaries may derive from the same instruments. They cannot establish an intake depth, a phase correction or a second independent validation set. See [clock checks](clocks.json), [layer comparisons](pier-contrast.json) and the [frozen sampling plan](decker-pier-plan.md).

The nominal coordinate passed the initial numerical screen. Emmaton's median error across starts went from 913.28 to 912.89 µS/cm. The median of the six paired percentage changes was −0.0534%. The two medians are different summaries. No other station changed.

| Replacing the old coordinate with | Full-period improvements | Week-two improvements |
| --- | ---: | ---: |
| DWR registered position | 6 of 6 | 5 of 6 |
| Same, readings scaled down 3% | 6 of 6 | 5 of 6 |
| Same, readings scaled up 3% | 6 of 6 | 5 of 6 |
| Same, single most influential point omitted | 6 of 6 | 5 of 6 |
| Five physical metres upstream of registered position | 6 of 6 | 5 of 6 |
| Five physical metres downstream of registered position | 0 of 6 | 1 of 6 |

These are [sensitivity checks](stencil.json) specified [after the nominal result](decker-position-plan.md). The two bounds stay between the same cell centres. Reconstruction differed from direct extraction by at most 6.83 × 10⁻¹³ µS/cm on the first start. The spatial test defeats the claim that this subpixel movement demonstrates improved forecasting. Retain the registry as geographic evidence and keep the existing sampling convention. Neither hypothetical offset is a calibration target.

## How much water actually crosses Decker Island?

The north and south openings connect **414 and 416**, at either end of reach 494. The 495 reach leading to Emmaton runs from 416 to 353. Changing the pool can affect that reach only through its own branches and flow direction.

| Start | Five-minute steps | Opposite weir signs | Two competing sources at 416 | Two competing sources at 353 | Peak stage in 495, m |
| --- | ---: | ---: | ---: | ---: | ---: |
| [19 Aug](aug19-inventory.json) | 4032 | 46 | 167 | 1963 | 1.982 |
| [3 Sep](sep03-inventory.json) | 4032 | 74 | 193 | 1954 | 2.098 |
| [3 Oct](oct03-inventory.json) | 4032 | 138 | 203 | 1945 | 2.194 |
| [18 Oct](oct18-inventory.json) | 4032 | 134 | 216 | 1927 | 2.358 |
| [2 Nov](nov02-inventory.json) | 4032 | 172 | 212 | 1945 | 2.406 |
| [19 Nov](nov19-inventory.json) | 3984 | 204 | 229 | 1965 | 2.552 |

Each competing source must supply at least 10% of the modeled channel and pool inflow in a step. The count excludes external node flows. Opposite weir signs identify simultaneous entry and exit somewhere on the island. They do not show that the same parcel traversed the island in that step. Likewise two incoming sources at 353 may mean that Horseshoe Bend itself is supplying the river.

The [two-volume test](decker-exchange-plan.md) reused the existing wet storage. Each opening received one half's concentration. Water entered or left its own half and the difference of port flows determined the compensating transfer. The complete-mixing control reproduced the previous outputs exactly. Under the split with no extra mixing, Emmaton worsened in five of six full runs. Relaxing the two concentrations over 12.4206 hours still worsened five. Both changed 102 station runs for the better and 61 for the worse at a relative tolerance of 10⁻⁹. Small average gains disappeared in the eight excluded gauges. Keep the combined reservoir. See [substep accounting](decker_marsh.py), [local results](marsh-decisions.json) and [all errors](marsh-scores.json).

## Width, depth and direction

The [original 20 cross sections](../bay_channel_shapes_20261228/sections.json) use terrain averaged over thirds of the connected water. The channel starts at node 416. Across the first 15 sections a closed bank appears on either side. At the final five, the normal extends out into the Sacramento. A median bank fraction across the first 15 is an extrapolation at the pier, 78.8% of the way along the mapped axis.

* The zero-to-one-metre envelope clips most steps. A [separate 2.5 m survey](elevations.json) reproduced the original fractions at 0 and 1 m and retained 15 common sections. It failed its preregistered support rule when 50 samples exceeded the envelope on the November 19 replay. That trial stopped before predicting.
* A [new registration](decker-banks-plan.md) extended the survey to 3 m. The [moving thirds](moving.json) and [fixed geographic cuts](anchored.json) both cover the complete stage range at those same 15 sections. The two calculations only change the shares of the water in the model. Neither invents new flooded volume. Each five-minute update transfers donor concentration with any redistributed water.
* The [density-driven transverse test](decker-pressure-plan.md) reached at most 0.0136 m/s of modeled cross-channel speed with the standard closure. That is the added component rather than a velocity measurement. It reduced the full-period error slightly relative to the single-section model but lost to the six-stream control on all six starts. Neither stable vertical damping nor removing bend circulation recovered the daily range difference on any paired day under either clock. See [pressure contrasts](pressure-contrast.json).

## Where does the side channel end?

A nearest-axis partition across 494, 495, 433 and 434 closes the survey at the mouth. It is a mathematical division of shared water. The [survey](ownership.json) bounded all 20 profiles, with the reference point on the left third under both position definitions and every one of the 25 levels. A previous estimate based only on closed sections missed this widened area.

To illustrate the difference, the model stores water in six equal-volume cells across 1,273 m. At 1 m water level, counting volume along the original mapped axis puts the original gauge near 768 m in those cells. Counting distance puts it near 1,003 m. The corresponding registry distances are 765 and 1,001 m. Normalizing by left-side travel time puts the registry pin at about 771 m. These are alternative ways to locate a point within the solved inventory. They do not move the physical gauge.

The [survey](ownership.py) ran. The [sampling experiment](decker-mouth-plan.md) did not reach its prediction step. An automated review blocked staging the additional extraction script on the local research guest. The source is retained locally for review. No station or model result in this study uses that operator. Neither the geometric partition nor a predictive claim is adopted.

## Do two river sources arrive at the pier together?

Almost half of the hydraulic steps at 353 had two sizable incoming flows. This looked like a reason to resolve two river branches separately. The [direct test](decker-front-plan.md) instead asks how much new side-channel water enters when **both 433 and 434 are feeding 495**. It uses the actual concentrations leaving each source at each transport substep. The count of generic mixtures was misleading. Very little incoming water reaches the mouth under the required conditions.

| Start | Simultaneous substeps | All substeps | Share of water entering 495 at 353 | Source contrast, µS/cm |
| --- | ---: | ---: | ---: | ---: |
| [19 Aug](aug19-frontnull.json) | 64 | 42536 | 0.0874% | 17.4 |
| [3 Sep](sep03-frontnull.json) | 48 | 42887 | 0.0694% | 43.3 |
| [3 Oct](oct03-frontnull.json) | 87 | 39484 | 0.1237% | 103.7 |
| [18 Oct](oct18-frontnull.json) | 55 | 37530 | 0.0795% | 151.2 |
| [2 Nov](nov02-frontnull.json) | 96 | 37608 | 0.1318% | 138.0 |
| [19 Nov](nov19-frontnull.json) | 52 | 40003 | 0.0723% | 47.9 |

The final column weights the absolute source difference by side-channel inflow during eligible substeps. A large difference can be important at a particular moment, but the combined volume is small. Separating those arrivals by bank, by density or by bank plus lateral pressure failed the observed layer and broad error tests. Even the bank split's six very small wins over static bend memory left its full-period percentage change almost identical to the old control's. This rejects the tested **simultaneous** source mechanism. A previously delivered front can still persist through the reversal. See [port allocation](arrival.py), [mechanism eligibility](front-decisions.json) and [signed contrasts](front-contrast.json).


## Can deep water bring salt back during ebb?

The [counterflow experiment](decker-counterflow-plan.md) tested a density difference along the branch. The first trial moved equal and opposite amounts of water in the surface and bed layers. Two alternatives resolved each third of the channel separately, with and without additional damping where the denser water lay beneath fresher water.

All three variants produced opposing surface and deep flows in **two of 78** complete 25-hour blocks. Those occurred in the [3 October](oct03-axial.json) and [2 November](nov02-axial.json) runs. The largest extra velocity was 0.0135 m/s. The calculation preserved the combined discharge. These are model responses. No measured layer currents validated their frequency or speed.

Each changed the full-period median paired error by less than 0.06% relative to the single-section model. None improved on the existing six-stream alternative on any start, and none matched the observed signed mean or range contrast within a factor of two on any of the six days under either clock. See [comparison decisions](counter-decisions.json) and [daily contrasts](counter-contrast.json).

## Decision and next question

Keep the original solver and sampling convention. The more detailed alternatives did not resolve the salt supply, timing and vertical contrast together. Investigate the salt arriving **before** the mouth reverses, the amount of water stored between that mouth and the pier, and the true intake depth. An observed profile on each side of a reversal would distinguish a stored salt front from new arrival.

The [full score tables](scores.md) include the regional checks, the eight gauges withheld from initialization and the matched competitor comparisons. See the [reproduction guide](reproduce.md), [numerical checks](checks.txt) and [file identities](receipts.json) to audit the results.
