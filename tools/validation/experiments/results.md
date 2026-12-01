# Experiments: results (27 Nov 2026)

Part of the model's validation and calibration (issue #33). Each experiment runs DWR's historical inputs twice: once as it was, and once with the intervention taken away. The intervention is taken away by changing gate settings in the run's own copy of DWR's gate file; nothing else changes. Both runs are scored against measured daily means while the intervention was in place.

- **What runs:** DSM2 v8.5.1 (HYDRO, QUAL) on DWR's input set 2026-04-16. The as-built runs have code fingerprint `682f3c4c660d`; the corrected "without" runs `55acbf9295ca`. The two differ only in how a gate override is written (the correction below), not in any maths. The 2015 barrier and 2023 gate runs have `cc3bb5e8aee1`, which adds only timing of each run's phases. Both barrier experiments were run again on 28 Nov (2021 `b61961a26ca3`, 2015 `4eeb19e0e546`) when Franks Tract's station came to be compared with the tract's own water (below); nothing else in them changed.
- **Where the numbers are:** `data/sf-bay-delta/experiments/` holds every run with when it ran and its fingerprints. These results were read from `experiments.html`; since 3.0 (#154) the experiments are on the review page (`validation/`).
- **Units:** salinity as EC in µS/cm; net flow tidally filtered, in m³/s.
- **Columns:** "Diff." is model less measured; "abs." is the mean absolute difference of daily means. The **effect** is the run without the intervention less the run as it was, as on the page: how much saltier (+) the water would have been without it.

**A correction made before these results.** The first "without" runs (06:48 and 07:24 UTC) were wrong, and these results replace them:
- Writing an override into a copy of DWR's gate file garbled the record, because DWR's records are stored in a form `dsstool` misreads when writing over them. The barrier stayed in place from July to September in the "never built" run.
- The two runs then came out identical over those months, which is how it was caught.
- **The fix.** `dsstool delete` removes the run's blocks first; the series is then written afresh, read back and compared, and the run stops if they differ.
- **The live cycle was never affected.** It writes its gates into fresh files, and its current gate series read back clean.

## West False River emergency drought barrier, 2021

**What was done.** In the 2021 drought DWR closed West False River with a rock barrier, in from 1 June 2021 and closed from 25 June. The aim was to keep salt water from being drawn into Franks Tract and the central Delta.

**Data.** Measured salinity and flow come from edi.1162.2 (ref:hartman2024edb). Its Bay-Delta SCHISM runs, with and without the barrier, are compared beside ours.

**Judged** 1 June to 31 December 2021:

| Station | Measured | As built (diff., abs.) | Never built (diff., abs.) | Our effect | SCHISM's effect | SCHISM abs. with / without |
|---|---|---|---|---|---|---|
| Bethel Island (BET) | 864 | 708 (−156, 163) | 1,195 (+331, 412) | +487 | +287 | 61 / 347 |
| Old R. at Bacon Island (BAC) | 613 | 580 (−34, 60) | 1,049 (+436, 439) | +452 | +72 | 106 / 167 |
| Franks Tract (FRK) | 738 | 615 (−123, 137) | 1,193 (+455, 500) | +549 | | |
| Holland Cut (HOL) | 679 | 568 (−111, 115) | 1,047 (+368, 389) | +473 | | |
| Fisherman's Cut (FCT) | 928 | 867 (−61, 154) | 1,403 (+475, 520) | +489 | | |
| False River (FAL) | 1,137 | 1,245 (+108, 276) | 1,634 (+496, 555) | +389 | | |
| Old R. at San Joaquin (OSJ) | 614 | 554 (−60, 77) | 792 (+179, 211) | +216 | | |
| Middle River (MDM) | 528 | 466 (−62, 63) | 627 (+100, 103) | +162 | | |
| Threemile Slough (TWI) | 1,279 | 1,290 (+12, 233) | 1,321 (+42, 263) | +33 | | |
| Dutch Slough (DSJ) | 1,611 | 1,708 (+97, 326) | 1,730 (+118, 305) | +21 | | |

Net flow, measured against the model as built and as never built:

| Station | Measured | As built (diff., abs.) | Never built (diff., abs.) |
|---|---|---|---|
| Fisherman's Cut | −10.2 | −8.7 (4.5) | +5.8 (17.2) |
| Old R. at San Joaquin | −16.1 | −65.5 (49.5) | −91.6 (75.6) |
| Old R. at Quimby Island | −5.3 | −34.6 (29.3) | −36.1 (30.8) |
| Holland Cut | +4.4 | −17.0 (21.4) | −7.4 (12.1) |
| Dutch Slough | −2.4 | +0.9 (4.6) | −1.1 (3.8) |

False River's flow gauge has only four days in the window, all before the closure, so that row is not scored. In the model, False River's net flow falls from 53 m³/s to 2.8 m³/s once the barrier closes.

**Reading:**
- **Which run is closer.** The barrier as built is closer to the measurements in 12 of 15 station series: 9 of 10 for salinity, 3 of 5 for flow.
- **Direction and size.** The model gets the barrier's effect right in direction and of the right size at the central Delta stations: a fall of 390–490 µS/cm at Bethel Island, Franks Tract, Holland Cut, Fisherman's Cut and False River.
- **Larger than SCHISM's.** At Bethel Island our effect is +487 against SCHISM's +287. At Bacon Island it is +452 against +72.
- **Too fresh with the barrier.** Our as-built run reads 110–156 µS/cm below measured at Bethel Island, Franks Tract and Holland Cut. SCHISM with the barrier is within 61 at Bethel Island. So the model likely overstates the protection the barrier gave, by up to about 200 µS/cm there.
- **Old River at the San Joaquin.** The model carries too much water up Old River, −66 against −16 measured, as built and as never built alike: a standing misfit in the channel network, not of the barrier.

## West False River emergency drought barrier, 2015

**What was done.** In the 2015 drought DWR first closed West False River with a rock barrier, and took it out that autumn. DWR's input set has it in from 14 May to 1 November 2015. In fact it closed on 28 May and was breached on 1 October, when its removal began (State Water Board's construction summary, ref:swrcb2016edb; #46). So its time in place is judged from 28 May to 30 September. The model runs still follow DWR's dates. It is the same barrier as in 2021, so this is the same test in a second year.

**Data.**
- Salinity comes from DWR's continuous stations, edi.2385.1 (ref:frantzich2026ncro), and from the CEMP stations at Franks Tract and Threemile Slough, edi.1177.9 (ref:nelson2026cemp).
- Net flow comes from edi.1162.2 (ref:hartman2024edb).
- No other model's runs for 2015 are published with them.

**Judged** 28 May to 30 September 2015, the barrier closed:

| Station | Measured | As built (diff., abs.) | Never built (diff., abs.) | Our effect |
|---|---|---|---|---|
| Bethel Island (BET) | 944 | 698 (−246, 246) | 1,237 (+294, 311) | +540 |
| Old R. at Bacon Island (BAC) | 724 | 555 (−169, 169) | 1,048 (+324, 340) | +492 |
| Franks Tract (FRK) | 814 | 575 (−239, 239) | 1,215 (+401, 401) | +639 |
| Holland Cut (HOL) | 770 | 545 (−224, 224) | 1,069 (+299, 315) | +523 |
| Fisherman's Cut (FCT) | 999 | 821 (−179, 179) | 1,369 (+370, 370) | +548 |
| False River (FAL) | 1,237 | 1,283 (+46, 104) | 1,699 (+462, 462) | +416 |
| Old R. at San Joaquin (OSJ) | 663 | 515 (−148, 148) | 775 (+112, 135) | +260 |
| Threemile Slough (TWI) | 1,459 | 1,304 (−155, 168) | 1,344 (−116, 142) | +39 |
| San Joaquin R. at Blind Point (BLP) | 3,078 | 3,217 (+139, 335) | 2,925 (−153, 266) | −291 |

Net flow:

| Station | Measured | As built (diff., abs.) | Never built (diff., abs.) |
|---|---|---|---|
| Fisherman's Cut | −4.4 | −9.2 (5.0) | +4.9 (9.6) |
| Old R. at San Joaquin | −28.3 | −60.4 (32.3) | −84.5 (56.2) |
| Old R. at Quimby Island | −21.2 | −32.2 (11.1) | −33.3 (12.1) |
| Holland Cut | +3.4 | −14.6 (17.9) | −5.1 (8.7) |
| Dutch Slough | −3.5 | +0.1 (4.3) | −1.9 (3.3) |

False River's flow gauge reads only on 14–21 May, while the barrier was being built, and 11–31 October, after it was breached. In October it reads −23 to −175 m³/s: water running through the breach, which DWR's inputs still have closed (#46). Neither falls in the judged window, so the row is not scored, as in 2021.

**Reading:**
- **Which run is closer.** As built is closer in 9 of 14 scored series: 6 of 9 for salinity, 3 of 5 for flow.
- **Effect.** The model's effect is almost the same as in 2021: a fall of 490–550 µS/cm at Bethel Island, Bacon Island, Holland Cut and Fisherman's Cut, and 640 in Franks Tract.
- **Too fresh with the barrier, again and more so.** The as-built run reads 169–246 µS/cm below measured at those stations, against 110–156 in 2021.
  - At Bethel Island, January to April 2015 (no barrier) the model is 20–140 µS/cm fresh. From June to October (barrier in, then breached on 1 October) it is 210–445 fresh. In November and December (barrier out) it is 100–170 fresh.
  - So most of the shortfall, about 200 µS/cm at Bethel Island, comes with the barrier. The never-built run, saltier than measured by about 200, is the closer of the two at Bethel Island.
  - In 2021 SCHISM's effect at Bethel Island was 287 against our 487. Both years say the same: the model overstates the barrier's protection, by about 200 µS/cm at Bethel Island.
- **Old River at the San Joaquin.** Too much water goes up Old River again, −60 against −28 measured: the same standing misfit as in 2021.
- **Blind Point.** In the model the lower San Joaquin at Blind Point is about 240 µS/cm saltier with the barrier than without. That is too small to judge against the station's day-to-day misfit (abs. about 400).

**Franks Tract, corrected 28 Nov 2026 (#42).** The measured Franks Tract station (CEMP's FRK) stands in the tract's open water, mid-tract (38.0464 N, 121.5981 W). It was first compared with DWR's own FRK output, which is channel 121: Old River along the tract's east edge, 1.5 km away. DSM2 models the tract itself as the reservoir `franks_tract`, so the station is now compared with the reservoir's water. The as-built shortfall there fell from 205 to 123 µS/cm in 2021 and from 361 to 282 in 2015. So a fifth to two fifths of that station's misfit (22% in 2015, 40% in 2021) was where it was compared, not the model. Bethel Island and Holland Cut are channel stations and are unchanged: the model still reads fresh there with the barrier in.

## Suisun Marsh Salinity Control Gates, summer 2018

**What was done.**
- For the first time in summer, the Montezuma Slough gates were run with the tide to draw fresher water into Suisun Marsh for Delta smelt.
- Flashboards went in on 27 July, the gates were operated from 2 August to 7 September, and usual operations resumed on 17 October.
- Without the action, the gates stand open with the flashboards out, as in summer 2017.

**Data.** Measured salinity comes from edi.876.9 (ref:hartman2026smscg). No other model's runs are published with it.

**Judged** 27 July to 16 October 2018:

| Station | Measured | As built (diff., abs.) | No action (diff., abs.) | Our effect |
|---|---|---|---|---|
| Montezuma Sl. at the gates (MSL) | 6,113 | 5,956 (−157, 386) | 6,757 (+644, 873) | +801 |
| Montezuma Sl. at National Steel (NSL) | 7,300 | 6,836 (−464, 644) | 8,647 (+1,347, 1,565) | +1,811 |
| Montezuma Sl. at Beldens Landing (BDL) | 8,327 | 8,418 (+91, 724) | 12,672 (+4,344, 4,344) | +3,788 |
| Montezuma Sl. at Hunter Cut (HUN) | 13,063 | 12,973 (−90, 496) | 15,055 (+1,993, 2,265) | +1,885 |
| Suisun Sl. at Volanti (VOL) | 10,752 | 8,403 (−2,349, 2,349) | 11,259 (+507, 1,641) | +2,856 |
| Suisun Sl. at Godfather (GOD) | 15,147 | 12,933 (−2,214, 2,214) | 14,700 (−447, 777) | +1,768 |
| Grizzly Bay (GZL) | 16,349 | 15,859 (−490, 680) | 16,059 (−291, 514) | +199 |
| Honker Bay (HON) | 12,118 | 11,485 (−633, 806) | 11,238 (−880, 1,006) | −242 |
| Ryer Island (RYC) | 15,014 | 13,724 (−1,291, 1,309) | 13,660 (−1,354, 1,369) | −64 |
| Sacramento R. at Mallard Island (MAL) | 9,519 | 9,682 (+163, 436) | 9,383 (−136, 573) | −299 |
| Sacramento R. at Collinsville (CSE) | 5,275 | 5,767 (+493, 543) | 5,517 (+242, 436) | −251 |
| Sacramento R. near Sherman Island (SSI) | 1,286 | 1,965 (+679, 679) | 1,889 (+603, 603) | −76 |
| Sacramento R. at Rio Vista (RVB) | 163 | 197 (+34, 34) | 195 (+32, 32) | −2 |

**Reading:**
- **Montezuma Slough.** The model sees the action clearly along the slough itself. The as-built run is within 90–460 µS/cm of measured on average at all four stations. Without the action they would have been 0.8–3.8 mS/cm saltier, and that run misses by 0.6–4.3 mS/cm.
- **Western marsh.** In Suisun Slough the as-built run is about 2.3 mS/cm too fresh, and the no-action run is closer. The model carries the freshening too far west, or DWR's island water use there is off.
- **River and bays.** Salinity rises about 250–300 µS/cm at Mallard Island and Collinsville, as fresh water is drawn into the marsh. That is too small an effect to judge against the bays' and river's own misfits.
- **Overall.** As built is closer at 7 of 13 stations: all four on Montezuma Slough, and three of the bay and river stations.

## Suisun Marsh Salinity Control Gates, summer 2023

**What was done.**
- 2023 was a wet year. The State Water Project's incidental take permit required 100 thousand acre-feet of water to be used to freshen the marsh for Delta smelt.
- DWR put the Montezuma Slough flashboards in on 14 August and ran two of the three gates with the tide from 15 August until the water was used, on 18 October.
- The gates were then left open until they were closed for repairs on 6 November.
- Without the action, the gates stand open with the flashboards out, as they had from 11 June.

**Data.** Measured salinity comes from edi.876.9 (ref:hartman2026smscg), as for 2018. Hunter Cut has only 32 days in the window and Volanti 65; the others have 82–84.

**Judged** 14 August to 5 November 2023:

| Station | Measured | As built (diff., abs.) | No action (diff., abs.) | Our effect |
|---|---|---|---|---|
| Montezuma Sl. at the gates (MSL) | 2,462 | 2,834 (+371, 525) | 3,394 (+932, 953) | +561 |
| Montezuma Sl. at National Steel (NSL) | 2,746 | 3,169 (+423, 593) | 4,484 (+1,738, 1,738) | +1,315 |
| Montezuma Sl. at Beldens Landing (BDL) | 3,401 | 3,854 (+453, 699) | 7,948 (+4,547, 4,547) | +4,019 |
| Montezuma Sl. at Hunter Cut (HUN) | 8,162 | 8,064 (−98, 379) | 10,701 (+2,539, 2,539) | +2,294 |
| Suisun Sl. at Volanti (VOL) | 5,834 | 3,959 (−1,876, 1,876) | 6,643 (+809, 1,856) | +2,753 |
| Suisun Sl. at Godfather (GOD) | 10,326 | 7,809 (−2,517, 2,517) | 9,922 (−404, 903) | +2,113 |
| Grizzly Bay (GZL) | 11,166 | 11,008 (−158, 539) | 11,247 (+80, 569) | +238 |
| Honker Bay (HON) | 7,324 | 7,378 (+54, 860) | 7,052 (−272, 828) | −326 |
| Ryer Island (RYC) | 10,286 | 9,250 (−1,036, 1,066) | 9,148 (−1,138, 1,159) | −103 |
| Sacramento R. at Mallard Island (MAL) | 5,411 | 6,048 (+637, 866) | 5,675 (+264, 688) | −373 |
| Sacramento R. at Collinsville (CSE) | 2,475 | 3,178 (+703, 773) | 2,907 (+432, 630) | −271 |
| Sacramento R. near Sherman Island (SSI) | 503 | 931 (+429, 429) | 869 (+366, 366) | −62 |
| Sacramento R. at Rio Vista (RVB) | 139 | 135 (−4, 7) | 135 (−4, 7) | −1 |

**Reading:**
- **Montezuma Slough.** As in 2018, the model sees the action clearly along the slough. Without it the four stations would have been 0.6–4.0 mS/cm saltier, and that run misses by 0.9–4.5 mS/cm. The as-built run is within 100–450 µS/cm of measured on average, this time on the salty side at the three upper stations.
- **Western marsh, in a second year.** Suisun Slough again reads too fresh as built, by 1.9–2.5 mS/cm (2.2–2.3 in 2018), and the no-action run is again closer. So this misfit is not a feature of one year. It is now seen in a wet year as well as in a below-normal one.
- **River and bays.** The model's Sacramento River below Rio Vista reads 430–700 µS/cm salty in both runs. The action's effect there (−270 to −370) is smaller than that misfit, so the no-action run comes out closer only because it is fresher.
- **Overall.** As built is closer at 7 of 13 stations: all four on Montezuma Slough, Grizzly Bay, Ryer Island and Rio Vista. That is the same count as in 2018.

## The circulation round Franks Tract (28 Nov 2026, #41, #42)

**The flow gauges as a cross-section.** These are the central Delta's flow gauges: Old River at the San Joaquin (OSJ), Old River at Quimby Island (ORQ), Holland Cut, Fisherman's Cut, False River and Dutch Slough.
- **The data.** ORQ is read from HYDRO's tidefile (channel 119), since DWR's output files name no station there.
- **The signs.** Each gauge's and channel's sign was checked: both are positive seaward.
- **Monthly means, 2021, measured / model as built, m³/s:**

| 2021 | OSJ | ORQ | Holland Cut | Fisherman's Cut | False River |
|---|---|---|---|---|---|
| April | +31 / −73 | +27 / −24 | +9 / +4 | +11 / +5 | −47 / +56 |
| May | +32 / −75 | +20 / −28 | +2 / 0 | +14 / +4 | −56 / +50 |

**What it shows.** Whenever the False River gap is open, the model runs the net circulation round Franks Tract the wrong way:
- **Measured.** About 50 m³/s comes in from the San Joaquin through False River and goes back out north along Old River.
- **Model.** The water goes south up Old River and out through False River.
- **Both years.** 2015 shows the same: April–May and October–December, False River −43 to −63 measured against +21 to +58 in the model.

This net flow is driven by the tides, through the tract's openings, with no river or pump behind it: tidal pumping.

**Why the model cannot make it.** DWR's Franks Tract is one fully mixed reservoir, and every one of its seven connections has the same coefficient for flow in as for flow out (`reservoir_std_delta_grid.inp`). With the flood and the ebb passing each opening alike, it has no way to make this circulation.

**What follows from it:**
- **Old River.** This is the likely cause of Old River's too-southward net flow (#41).
- **The barrier.** It is the likely cause of the barrier looking too protective at Bethel Island and Holland Cut (#42). In the real Delta False River brings San Joaquin water into the tract, and the barrier stops that; in the model the gap already runs the other way.

**What we do about it.** We set no asymmetry at the tract's openings ourselves. That would be tuning one place until the gauges agree. It stays a recorded misfit, with its cause known, unless a published source for the openings' flood and ebb behaviour turns up. DWR's own historical runs should be checked for the same reversal next.

### A trial: the flooded islands' openings passing water unequally (28 Nov 2026)

**Why the circulation can't form.** DSM2 takes the flow through each opening of a reservoir as Q = C √(2g Δh), with C = COEF_IN for flow into it and COEF_OUT for flow out (hydrolib/reservoirs.f90). With them equal, the flood and the ebb pass each opening alike, and tidal pumping cannot happen. DWR's own 2012 calibration report lists "Franks Tract area representation / improve flow around Franks Tract" among its remaining issues (Liu and Sandhu 2012, DWR-1403, slide 27, ref:liu2012dsm2).

**What was tried.** DWR already sets one flooded island's openings unequal: Liberty Island, in 7500, out 5625. The trial gave every flooded-island reservoir DWR left equal (Franks Tract, Little Franks Tract, Mildred Island) that same ratio, COEF_OUT = 0.75 COEF_IN.
- Nothing was fitted to the gauges.
- The prediction, written down before the runs: water should come in through False River and leave along Old River.
- All four experiments were rerun (`--reservoir-out-ratio`; the run's own copy of DWR's grid file).

**What it did:**

| Net flow, m³/s, judged period | Measured | As built | Unequal openings |
|---|---|---|---|
| False River, 2021, barrier in | −51 | +52 | +40 |
| False River, 2015, barrier in | −48 | +47 | +37 |
| Old River at the San Joaquin, 2021, no barrier | −5 | −88 | −77 |
| Holland Cut, 2021, barrier in | +5 | −13 | −15 |
| Old River at Quimby Island, 2021, barrier in | +2 | −33 | −34 |

- **The direction was right, the size far too small.** False River moved about 10 m³/s the measured way in both years, against a gap of about 100. The circulation did not reverse.
- **Salinity.** The stations moved by a few per cent at most. Across all four experiments' station fits: 15 better, 11 worse, 88 within 5%. The Suisun Marsh years did not change.
- **Verdict.** Not adopted: the live model keeps DWR's coefficients. Liberty's ratio is one island's calibration, and a stronger one chosen here would be fitted to these gauges.

**Where it goes next.** Each opening's own in/out losses, from its measured shape and which way it faces the flow, with real currents in the flooded islands. That is #115, the flooded-island element. #41 and #42 stay open.

### The surveyed reservoirs' volume (29 Nov 2026, #123)

**Why.** HYDRO takes each reservoir's volume from its area against level (RESERVOIR_VOL in `reservoir_std_delta_grid.inp`) and draws a straight line between its rows. At Franks Tract and Clifton Court, DWR's tables have no row between −5 m and −1 m NAVD88. The line between those rows counts water that the basins' measured beds do not hold. DWR's own single-beam surveys show this:
- Franks Tract, April 2018: 714,639 soundings (ref:dwr2018franks).
- Mildred Island, May–June 2018: 210,817 soundings (ref:dwr2018mildred).
- Clifton Court Forebay, January–March 2016: 502,002 soundings, with the bed taken from the field `Corrected_Depth` (ref:dwr2016clifton).

**What changed.**
- **Below 0 m.** Each basin's rows come from its survey, binned at 50 m (`tools/validation/solver/bathymetry.py`). They are the levels at which the sounded area reaches set shares of the whole: every 1/32, and finer near the bed. Each area is scaled to DWR's area at 0 m.
- **The assumption.** The scaling assumes the unsounded edge lies as the sounded water does.
- **The check.** Each new table holds within 3% of its soundings' own volume.
- **Above 0 m.** DWR's rows are kept.
- **Nothing was fitted.**

| Reservoir | Volume below 0 m, DWR's table, Mm³ | From the survey, Mm³ |
|---|---|---|
| Franks Tract | 35.7 | 18.9 |
| Mildred Island | 12.1 | 12.1 |
| Clifton Court Forebay | 22.1 | 11.8 |

**What it did.** All four experiments were rerun (`experiment.py --reservoir-surveys bathymetry`).
- **The fits.** 113 of 114 judged-period station fits moved by less than 5%. The one beyond it is Old River at Bacon Island, 2021, as built: 62 → 66 µS/cm from measured.
- **The stations round the tract, 2021.** Four moved slightly the wrong way, by 3–4%: Bethel Island, Franks Tract, Holland Cut and Old River at the San Joaquin. In 2015 the same four moved by about 1%, both ways. This is recorded, not explained.
- **Flows.** Net flows moved by 0.1 m³/s or less everywhere.
- **The barrier's effect.** It is unchanged within 3 µS/cm. At Franks Tract in 2015 it was −450 and is now −448 µS/cm (as built less no barrier); at Bethel Island in 2021, −379 and now −380.
- **The Suisun Marsh years.** They did not move.

**Why so little.** Over weeks, a mixed basin's mean salinity is set by the water passing through it. Its volume sets how quickly it follows, not where it settles. Most of the tide's rise and fall also lies above 0 m, where the tables are DWR's.

**Verdict.** Adopted (`reservoir_surveys = "bathymetry"` in `regions/sf-bay-delta/dsm2.toml`). The survey is a measurement, DWR's table has a known gap, and no check moved beyond noise. So the basins' overstated volume is not why the barrier looks too protective (#42). That stays with the circulation round the tract (#41). The published experiments were rerun with the surveyed tables.

### The land drains' salt, balanced (29 Nov 2026, #43)

**Why.** DWR's inputs balance the water each land unit takes and returns (diversion, seepage, drain), but not the salt. Each drain's salinity is a fixed seasonal cycle. Suisun Marsh's drains return about 0.9–1.6 mS/cm, while the sloughs they drain into run 6–15 mS/cm in these summers.

**What was tried.** Rath, Hutton and Roy's method (2025, section 3.3, ref:rath2025salt), in `fdmr_plugins.dsm2.drains`:
- after a run, for each land unit (node) and six-month window, divide the salt its diversion and seepage took by the salt its drain returned;
- scale the drain's salinity by that ratio and run QUAL again, four passes.

Rath et al. balanced five inner-Delta subregions; here every unit is balanced on its own. The middle 80% of units ranged 0.18–16 in salt taken over salt returned at first, and 0.96–1.00 after four passes. All four experiments were rerun (`experiment.py --drain-balance 4`).

**What it did, as-built runs, judged period** (a fit is better or worse beyond 5%):

| Experiment | Better | Worse | Same |
|---|---|---|---|
| False River barrier, 2015 | 3 | 0 | 12 |
| False River barrier, 2021 | 0 | 8 | 8 |
| Suisun gates, 2018 | 7 | 1 | 5 |
| Suisun gates, 2023 | 2 | 5 | 6 |

- **Suisun Slough, the target, gains in both years.** Volanti's misfit goes from 2,630 to 1,234 µS/cm in 2018 and from 1,857 to 1,504 in 2023. Godfather's goes from 2,381 to 1,667 and from 2,196 to 1,930.
- **The inner Delta loses in 2021.** Middle River goes from 56 to 121 µS/cm off. Old River at Bacon Island, Old River at the San Joaquin, Franks Tract, Holland Cut and Dutch Slough are 9–28% worse. Their drains' salinity fell.
- **Montezuma Slough loses in 2023** (Beldens Landing from 791 to 886), and Beldens loses in 2018 too.

**Verdict.** Not adopted: one rule for every land unit helps the marsh and hurts the islands. Marshes and farmed islands store and return salt differently, which needs land units by type (#128). #43 is closed as a known misfit, shown on the experiments page.

## What this says about the model

**What these experiments test:**
- The Delta's flow and salinity as the map shows them: DWR's DSM2 on its own inputs, run by the model runner.
- They do not test the spreading maths written here. Measured dye clouds test that (`tools/validation/rhine_dye`).

**Standing misfits.** Each is now seen in two years, so none is a feature of one year:
- Old River at the San Joaquin's net flow: −60 to −66 m³/s modelled against −16 to −28 measured, in 2015 and 2021, with or without the barrier (#41). Closed as a known misfit on 29 Nov 2026. Ruled out, each by a run: the openings' in/out ratio, the tract in 2D, its surveyed volume, a finer grid, and measured breach widths (tools/validation/solver/README.md). It is shown on the experiments page.
- Franks Tract to Bethel Island reading fresh with the barrier in, in 2015 and 2021. The model overstates the barrier's protection by about 200 µS/cm at Bethel Island (#42). The tract's overstated volume is not the cause (#123). It goes with #41's reversed circulation, and is closed with it as a known misfit (29 Nov 2026).
- The western marsh (Suisun Slough) reading 1.9–2.5 mS/cm fresh with the gates operating, in 2018 and 2023 (#43). Closed as a known misfit on 29 Nov 2026 (the trial below).
- The Sacramento River below Rio Vista reading 400–700 µS/cm salty, in 2018 and 2023 (#44), closed as a known misfit on 29 Nov 2026. Outflow and the Martinez boundary are ruled out; the cause is narrowed to QUAL's mixing in the lower Sacramento, DWR's calibrated dispersion. No published replacement was found, and a model-wide dispersion law comes with our own transport (#124). It is shown on the experiments page.
- Ryer Island reading about 1 mS/cm fresh, in 2018 and 2023 (#45, closed as a known misfit on 29 Nov 2026).
  - **The station is compared in the right place.** DWR's output point (channel 447 at node 238) is 126 m from it.
  - **The error is local.** Measured, Ryer Island's water lies 70–77% of the way from Honker Bay's salinity to Grizzly Bay's; in the model, 51–52%. Both bays are within 0.8 mS/cm of measured.
  - **So it lies in the mixing.** It is how DSM2's channels, a one-dimensional stand-in for open bay, mix the two bays' water at that junction. It is shown on the experiments page as a known misfit.
- In October 2015 False River's flow gauge reads large flows while DWR's inputs have the barrier closed. This is not yet explained (#46).
- All are recorded here, not tuned away: DWR's own inputs and grid are used unchanged.
