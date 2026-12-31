# Two lanes in one canal

**A large difference across Railroad Cut does not translate to a large change at Middle River in this forecast.** In a conditional transport experiment the maximum hourly difference between the lanes was 17.39 µS/cm. Even sending their different water straight to the two branch mouths at junction 121 changed the incoming mixture for channel 144 by at most 0.97 µS/cm at the original stage. Reversing the two assignments changed the sign. Mixing first erased the difference.

Keep the existing model and the gauge assignments. No observed outcome entered this study. Nothing here establishes better predictions.

## What we tested

We started with the [survey and gauge siting audit](../delta_gauge_siting_20261231/README.md). We [registered the transport test](plan.md) after inspecting that study. The [donor and handoff tests](handoff.md) came after the first 60-second trial. Both use the same forecast.

Sturgeon 2.1.6, code 8cddc69ed847, region 25128e7f2345, calibration 49e141d8ca1e, ran with a nominal cycle of 04:45 UTC on 31 December 2026. Publication was at 06:37:35 UTC. We used 93 quarter-hour states from 07:00 UTC through 06:00 UTC on 1 January, taking 24 hourly samples. Both lanes started with the same water quality. We used linear interpolation of this issued trajectory, with no later observations. No comparison with DSM2 or claim about forecast accuracy follows.

### Physical support

We used [DWR’s 2 m survey products](https://catalog.data.gov/dataset/san-francisco-bay-and-sacramento-san-joaquin-delta-dem-for-modeling-version-4-3), the [previous water checks](../delta_gauge_siting_20261231/water-test.md) and the base display water maps © [OpenStreetMap contributors](https://www.openstreetmap.org/copyright), [Protomaps](https://protomaps.com/). Terrain elevations and the model stage use metres NAVD88. The input check verifies the frozen sources, vertical datum declaration, IDs, units, issuance and clocks. Missing map, survey or stage support disables the calculation or stops the audit.

At 50 m stations we require measured terrain under the ridge and two distinct low beds with at least 12 m of continuous mapped water on each side. The calculation needs three or more supporting sections and at least half the sampled locations. Any gap between them over 250 m disables the whole reach. These are stated screening choices. We already knew the counts when we selected them. We assign no exchange area to unverified ends. A 300 m gap between the first usable section of 258 and junction 121 limits the interpretation of a handoff.

| Reach | Eligible sections | Outcome |
| --- | ---: | --- |
| Railroad Cut 258 | 18/23 | Test |
| Victoria Canal 229 | 12/17 | Test |
| CCWD intake reach 230 | 33/34 | Test |
| Grant Line 213 | 22/30 | Off, internal 450 m gap |
| Bacon Island 106 | No matching fine grid | Off |

### Water and salt accounting

For each cross section we integrate over the longest continuous mapped wet interval on either side and that side's surveyed half of the ridge. We exclude areas outside this support. Depth is the positive part of the channel level minus bed elevation. Area gives the left storage fraction p. A wide-channel proxy gives the left flow fraction k using the integral of depth to the power 5/3. This simplifies [Manning conveyance by subdivision](https://www.hec.usace.army.mil/software/hec-ras/documentation/HEC-RAS_6.0_Reference_Manual.pdf#page=28) with equal roughness and energy slope and depth in place of hydraulic radius. It is not a local velocity survey. Sections receive equal weight. The [summary curves](profiles.csv) sample the finer 5 mm vertical grid used in the calculation.

The [budget kernel](lane_budget.py) prescribes the original water volume V from channel length times published area. It carries the published concentration C and a left excess load D. The two loads are pVC + D and (1 − p)VC − D. Define the lane difference d = D / (Vp(1 − p)). The left and right concentrations become C + (1 − p)d and C − pd. The corresponding outgoing faces use k instead of p. They preserve the original discharge-weighted mean exactly. This is a conditional perturbation, with no feedback to parent hydraulics.

Only through-flow has a single upstream end. We use the smaller end magnitude if both signs agree. We cap this by the combined supply entering the junction through other channels. Their flow-weighted concentration b is a donor estimate. There is supported through-flow at 1,336 of 1,380 minute steps in 258, 1,362 in 229 and 1,314 in 230. Every through-flow step has a donor. In the remaining steps there is no unambiguous through-flow. Other sources, storage changes and withdrawals retain the parent's common load change.

For supported flow Q we integrate the following change at constant midpoint coefficients over one step.

    dD/dt = Q [(k − p)(b − C) − k(1 − k)D / (Vp(1 − p))]

A sealed divider permits different residence times with no lateral movement. For a submerged divider we cap movement by through velocity times the sum of submerged vertical openings. Each opening uses water above the surveyed crest times its 50 m represented length scaled by hydraulic length over drawn length. Water transfers toward the survey storage fraction and carries its donor concentration. A second variant uses remaining capacity equally in both directions, relaxing the difference exponentially. Both signed directions occur. This capacity is a stress scale. We have no measured cross-bank pressure difference, transverse velocity, gate coefficient or head loss.

EC is the model's transport proxy. We also pass published practical salinity through the same passive calculation separately. The constrained totals are volume times each proxy. We do not infer salt mass in kilograms or enforce a nonlinear EC conversion within each lane.

## What survived the checks

The table gives median and maximum absolute lane differences over the 24 hourly samples in µS/cm, using the 60-second step.

| Channel | Sealed | Signed transfer | Transfer plus paired exchange |
| --- | ---: | ---: | ---: |
| 258 | 4.72 / 19.65 | 4.24 / 17.79 | 4.01 / 17.39 |
| 229 | 0.060 / 0.298 | 0.056 / 0.266 | 0.041 / 0.220 |
| 230 | 0.625 / 1.991 | 0.584 / 1.638 | 0.355 / 1.624 |

* [Numerical checks](steps.csv) cover 45 runs. The largest 60 versus 30 second discrepancy at a shared quarter-hour was 0.00111 µS/cm or less and below 0.00000055 in practical salinity. The largest normalized budget discrepancy across the [run results](runs.csv) was below 1e−14. Use max(1, absolute parent quantity) as denominator. Numerical agreement does not validate the exchange law.
* [Supply checks](donors.csv) separate the two ends. Leaving contrast from 259 alone gave 17.57 µS/cm peak in 258. Keeping the junction 121 donor alone gave 2.07. The two signed traces add, but their absolute maxima need not. Halving incoming contrast gave 8.69 and eliminating it gave zero. Lagging same-end input by one quarter-hour gave 16.39. Subtracting or adding 25 cm to the level used for the geometry gave 21.30 and 14.43 respectively.
* [Junction 121](junction.csv) received water from 258 at 54 of 93 states. At 49 of these, 144 and 145 both drew water and the incoming through-flow had a 259 donor. We directed a common fraction of both incoming lanes separately to the two outlets, limited by each outlet's capacity. The remainder mixed completely. Equal and opposite load perturbations preserve total tracer supply. The largest numerical residual in that balance is below 1e−10.
* At those 49 times the absolute branch-mouth changes for 144 and 145 had medians of 0.21 and 0.20 µS/cm. The respective maxima were 0.97 and 0.82. Shifting levels down 25 cm raised the first maximum to 1.18. These are hypothetical mouth concentrations with no intervening dilution. We do not route them to a station.

### What the instrument would see

Left and right are defined looking from the channel start toward its end, even during reversal. A bank readout requires a verified same-channel marker, mapped water, a surveyed low bed and a supporting section within 25 m. [VCU’s documented left bank](https://water.waterboards.ca.gov/waterrights/water_issues/programs/drought/tucp/docs/2022/20221101_cond9_usbr.pdf#page=126) projects to 398 m along 229. The nearest usable section is 450 m. The surrounding aerial and terrain evidence does not justify assigning that reading to one modeled lane. Middle River is on 144, outside 258. **All readouts keep the published mean.** Synthetic readout changes are tested independently of transport.

Next seek simultaneous cross-channel measurements at the outlet of 259 and inside 258, including lateral head and flow, salt, sensor elevations and a reference at 121. Confirm the side of the path carrying the measured water before any independent forecast trial.

## Reproduction

Use [the frozen inputs](inputs.json) and Python 3.11+, NumPy, pyproj, Shapely 2, rasterio, fdmr_py and pytest. Keep this directory next to the siting study. ISSUED is the archived 04:45 Sturgeon publication with its source manifest. Use the original DWR archive names. The tests need only the code, saved outputs, NumPy and pytest.

    python experiment.py REPO ISSUED dem_south_delta_2m_20231103.zip dem_railroad_cut_2m_20250311.zip NEW_OUTPUT
    python -m pytest -q test_lane_budget.py

The [result record](result.json) includes disabled sites, original station coverage, observation gates and control residuals. No production files are written.
