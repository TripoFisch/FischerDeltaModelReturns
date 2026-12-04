# Sacramento bypass and operations budget

Adding measured Colusa/Yolo boundary terms reduces the **absolute November
upper-reach mean residual by 17.2%**, but leaves most unresolved and worsens the
April pulse on matched coverage. This is progress in accounting, not an improvement in forecast skill
or a new routing calibration. The [declaration](bypass_plan.json) was frozen before
the new bypass flow downloads. It preserves the already examined April pulse
and storm and adds November 17–December 1 as a separate calendar-window check.

## Completed comparison

The table uses one common interval mask across all available cases within each
row. Residuals are mean measured inflow minus outflow in **m³/s**. The changed
upper volume adds CDR, subtracts signed RCS, and subtracts Big Notch/FWB. The
lower volume is unchanged, but its reported support is the same mask.

| Window | Covered / total hours | Original Wilkins–Verona | Expanded upper volume | Verona–Freeport, unchanged |
|---|---:|---:|---:|---:|
| April pre-origin, 5–8 | 68.25 / 72 | −41.37 | −35.11 | −0.80 |
| April release pulse, 8–18 | 186 / 240 | +5.14 | +8.65 | +8.60 |
| April later storm, 20–26 | 123 / 144 | −59.65 | −56.12 | −20.29 |
| November 17–December 1 | 303 / 336 | −94.37 | −78.16 | +2.72 |

Dates are the exact UTC intervals in the declaration: April boundaries are
07:00 UTC; November boundaries are 08:00 UTC. Endpoints are exclusive windows
with endpoint observations used only to integrate supported intervals.

The mean-deficit reductions are 15.1% before the origin, 5.9% in the later storm,
and 17.2% in November. The pulse's absolute residual **increases 68.2%**. This
does not disprove the measured boundaries; it shows that unknown storage,
lateral terms and measurement errors still matter. The expanded November
volume retains an unresolved −85.26 million m³ on its **303 covered hours**;
it is not an estimated complete-event storage change.

**Coverage changes the pulse conclusion.** Without requiring the added gauges,
the original pulse ledger covers 217 hours and gives −8.53 m³/s. Requiring all
new boundaries leaves 186 hours and the original comparator becomes +5.14.
Comparing a new case directly with the old −8.53 value would attribute a change
in sampled intervals to physics. Every case-specific matched comparison and
the common intersection are retained in [the full result](results/20261204-bypass.json).

Big Notch's matched mean outflow is 1.057 m³/s during the later storm and zero
in the other three matched windows. That outflow correctly increases the
storm deficit; it must not be omitted merely because it hurts closure. Its
low-flow measurement uncertainty remains explicit. The empty Fremont crest
case is retained rather than silently filled. Internal Verona cancellation
closes within 2.99×10⁻⁸ m³, numerical roundoff only.

![Observed boundary accounting on identical intervals](../../../docs/quality/river-bypass-budget.png)

### What to measure next

1. Recover or establish modern discharge at the Sutter outlet and Natomas Cross
   Canal. Both enter below FSB and are still absent; do not reuse retired SSK/SBP
   ratings as contemporary observations. Seek the current operator archives,
   including their rating and quality history, before treating these as ungauged.
2. Obtain the Knights Landing gate dimensions, dated operating records, head on
   both sides and a validated flow relation. Check the quality-controlled RCS
   record and its sign. This separates actual Sacramento inflow from water
   stored, withdrawn or returned along the long Colusa Drain volume.
3. Survey modern river/tributary cross-sections and connected floodplain storage
   with synchronized stage observations. Compare inventory changes over **each
   covered interval**, not one whole-window endpoint difference against a
   gapped flow integral. Add independently recorded municipal/agricultural
   withdrawals and returns. Do not fit a storage coefficient to absorb the
   remaining −78 m³/s November residual.

These are discriminating measurements: they distinguish missing input from
release of stored water and rating errors. A future routing/storage change
still needs independent full-hydrograph and spill-tail validation.

## Boundaries and source evidence

The original upper volume includes Wilkins, Feather at Boyd's Landing/FSB, Bear,
and Verona. FSB already includes Yuba; adding Yuba again would double-count it.
The lower volume includes Verona, American and Freeport. The common-support
ledger cancels internal Verona exactly when combining the two reaches.

The Colusa case **expands the upper control volume** to include the drain from
Highway 20 to its Sacramento/Ridge Cut split. CDR enters that volume and signed
RCS flow leaves it toward Yolo. Negative RCS flow is retained as reverse
exchange. **CDR minus RCS is not a measured Knights Landing gate discharge.**
The added drain's storage change, lateral inflows and diversions remain unknown.
This topology follows the [USGS Yolo Bypass description](https://pubs.usgs.gov/sir/2005/5220/Introduction.html).

| Boundary | Evidence and treatment |
|---|---|
| [CDR, Colusa Drain at Highway 20](https://cdec.water.ca.gov/dynamicapp/staMeta?station_id=CDR) | Use measured sensor 20 event flow as an input to the expanded volume. |
| [RCS, Ridge Cut Slough](https://cdec.water.ca.gov/dynamicapp/staMeta?station_id=RCS) | Use signed event flow as its Yolo outflow. The provider also identifies quality-controlled WDL station A02939Q. |
| [KLG, Knights Landing outfall](https://cdec.water.ca.gov/dynamicapp/staMeta?station_id=KLG) | Gate percentages and stage, no current discharge sensor. Do not convert opening percentages to flow without independent geometry, head and discharge coefficients. Some raw percentages are outside 0–100; they do not establish closed gates. |
| [FWB, Big Notch](https://cdec.water.ca.gov/dynamicapp/staMeta?station_id=FWB) | A separate Sacramento-to-Yolo gated outflow operating since 2025. The provider warns of increasing discharge uncertainty between 0 and 500 cfs. Retain that limitation, including near-zero readings. |
| [FRE, Fremont crest](https://cdec.water.ca.gov/dynamicapp/staMeta?station_id=FRE) | Every retrieved April/November flow is a missing/below-rating sentinel. No numeric zero is invented. The crest case is retained with no common valid support. No unverified FRE-plus-FWB total is formed. |
| [SSK, Sacramento Slough](https://cdec.water.ca.gov/dynamicapp/staMeta?station_id=SSK), [SBP, Sutter Bypass](https://cdec.water.ca.gov/dynamicapp/staMeta?station_id=SBP) | Flow records end in 2012 and 2013. They cannot supply 2026 Sutter inflow. |
| [Natomas Cross Canal](https://waterdata.usgs.gov/monitoring-location/USGS-384649121361501/) | The location page lists no continuous, daily or field-measurement data types. No Natomas discharge is supplied. CDEC NCC is North Fork Cache Creek and is rejected. |
| [Sacramento Weir](https://waterdata.usgs.gov/monitoring-location/USGS-11426000/) | The 2026 daily-flow API queries return no rows. CDEC SAC and SWR are other locations, not this weir. SSW provides stage, not discharge. |

DWR's [November 25, 2026 operating-history article](https://water.ca.gov/News/Blog/2026/Nov-2026/The-Indispensable-Role-of-the-Sacramento-Weir)
says the Sacramento Weir's main gates last opened in January 2017. That rules
out a major main-gate opening as the April explanation, but does not provide a
continuous discharge/leakage record or cover November 26–December 1. USACE's
[construction update](https://www.spk.usace.army.mil/Missions/Civil-Works/Sacramento-Levee-Upgrades/Sacramento-Weir/)
places completion of the new passive expansion in 2027; the experiment does
not assume that future geometry already operates. DWR's
[Yolo operations page](https://water.ca.gov/programs/integrated-science-and-engineering/restoration-mitigation-compliance/yolo-bypass-projects)
describes the separate Big Notch completed in 2025. Its present status is not
substituted for historical gate operations.

## Accounting and limits

Each changed case and its original comparator use **the same covered
intervals**. A second comparison intersects support for every available case.
Flow gaps, sentinels, nonempty quality flags and conflicting duplicate times
remain invalid. Interpolation cannot cross more than 1.5 native sampling
intervals, capped at one hour. No delay is applied to a simultaneous measured
control volume. Positive residual means included inflow exceeds included
outflow; it is unresolved storage, missing net flux and measurement error.

No channel coefficients or live solver behavior change. In particular, the
earlier Gridley 1987–1998 upstream proxy, pre-April channel measurements and
November line geography remain explicit limitations of the travel-time tests.
A smaller covered mean residual does not establish a correct storage law,
spill residence-time distribution or better forecast skill.

The [clock check](results/20261204-bypass-clock.json) retains CDEC's year-round
PST convention, UTC = reported time + 8 h, including April. November WLK versus
the same USGS gauge agrees within 1% for 99.93% of 1,537 pairs; mean absolute
difference is 4.29 cfs versus about 36 cfs at ±1 h. April CDEC versus the frozen
USGS record has a systematic −179 cfs offset, consistent with a rating/source
vintage difference, not exact source parity. The residual standard deviation
is 22.58 cfs at the applied clock versus 78.64/79.64 cfs at ±1 h. No offset is
removed from the actual budget and no frozen April source is replaced.

[Metadata evidence](results/20261204-bypass-metadata.json) records the verified
stations and rejected lookalike identifiers. The numeric API responses remain
byte-for-byte in the [public observation archive](results/20261204-bypass-observations.tar.gz).

## Reproduce

Retain the immutable primary April dataset used by
[the earlier river budget](../river_budget/README.md). The new runner checks
all its source hashes before use. Public downloads are cached with original
bytes, URL, retrieval time, hash, units and flags; an existing cache is checked
and reused. The declaration is written before the first flow request.

```sh
python tools/validation/river_operations/bypass_fetch.py OBSERVATIONS
python tools/validation/river_operations/bypass.py APRIL_DATA OBSERVATIONS NEW_RESULT
python tools/validation/river_operations/bypass_plot.py \
  NEW_RESULT/results.json river-bypass-budget.png
```

For exact source replay, extract the retained archive's `observations/`
directory instead of downloading revised data. The [execution receipt](results/20261204-bypass-receipt.json)
links the plan, source bundle and original result hashes. Published JSON values
are unchanged; metadata receipt line endings are normalized to LF.

The computation runs in a private checkout on the Bay compute server, capped at
one CPU and 8 GiB, after the other research job finished: 1.276 CPU seconds,
77.1M reported peak memory, successful exit. The standard research worker was
restored and verified active. The GEFS timer remained active and the production
checkout is untouched. Seven unit tests cover signs, reverse flow,
internal-boundary cancellation, shared support, sentinel/flag rejection,
duplicate conflicts and the year-round PST source clock.
