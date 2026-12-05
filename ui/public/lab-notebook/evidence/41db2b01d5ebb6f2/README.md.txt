# Upper Sacramento boundary attribution

This offline experiment checks a missing measured boundary before changing river storage or travel coefficients. It expands the earlier Wilkins–Verona control volume to include the Sutter conveyance system, with Butte Slough near Meridian (`BSL`) as an upstream boundary. BSL is **not** measured Sacramento Slough outlet discharge, and adding it does not assume instantaneous transport to Verona. No production configuration changed.

`plan.json` froze the cases before retrieving their new numeric observations. `fetch.py` retains raw public CDEC responses, hashes, timestamps and failures; `run.py` rechecks those receipts and the earlier immutable April and bypass datasets. All cases use identical valid intervals, explicit signed flows, exact CFS-to-SI conversion and CDEC's year-round PST clock. Missing and flagged values never become zero.

## Observed results, December 4, 2026

Residual is measured inflow minus outflow, expressed as covered-interval mean m³/s. It combines unresolved storage, missing inflow/withdrawal and measurement error; it is **not forecast error**. These previously examined windows are attribution diagnostics, not new independent validation events.

| Window | Covered / total hours | Original upper residual | With Colusa / Big Notch boundaries | Also including BSL | Added measured BSL |
|---|---:|---:|---:|---:|---:|
| April 5–8 initialization | 68.25 / 72 | −41.37 | −35.11 | −22.67 | +12.44 |
| April 8–18 release pulse | 186 / 240 | +5.14 | +8.65 | +21.96 | +13.31 |
| April 20–26 storm | 123 / 144 | −59.65 | −56.12 | −36.55 | +19.57 |
| November 17–December 1 | 303 / 336 | −94.37 | −78.16 | −60.79 | +17.37 |
| November 20–December 1 transfer | 246 / 264 | −104.30 | −87.69 | −69.54 | +18.15 |

The measured boundary reduces the magnitude of the upper deficit in four windows, including 20.7% of the remaining November transfer deficit. It **worsens the release-pulse residual**. The physical accounting correction is retained with that regression visible. BSL costs no additional covered hours in these data. It leaves the lower Verona–Freeport residual unchanged; expanded exterior residuals are −23.48, +30.56, −56.84, −58.07 and −62.72 m³/s respectively.

The added volume agrees with the change in residual within 7.5e−9 m³; internal Verona cancellation is within 3.0e−8 m³. This proves arithmetic conservation of the measured ledger, not closure of the real system. November transfer still has 61.59 million m³ of unexplained upper-volume deficit on its 246 covered hours.

The BSL-to-historical-outlet straight-line distance is 49.20 km. No independently established maximum water velocity or wave speed permits a minimum arrival-time claim. Prespecified 0/6/12/24/48/72-hour source translations are reported only as window-edge sensitivity, all on identical source support. Across that grid, November transfer input volume changes by at most +0.777 million m³ (0.82 m³/s over the separate, fully covered 264-hour source window). The April storm changes by as much as −2.125 million m³. These are neither fitted lags nor physical travel bounds and are not substituted into the simultaneous ledger.

Tisdale has **zero valid discharge rows in every window**. Its April stage is nearly flat at 42.98–42.99 ft, despite varying neighboring stages; its November stage and LNB stage have no valid coverage. Thus this retrieval cannot establish Tisdale's actual flow, gate position or head. CDEC's May 2025 statement that Tisdale was temporarily removed may refer to the monitoring installation; it is not evidence that the whole physical weir was demolished. The frozen plan retains its original metadata wording; this interpretation corrects it without rewriting the declaration.

November BSL and lower Sutter stages decline, so storage release is physically plausible, but a point-stage decline does not quantify volume. SB3 also behaves differently from the lower stations. Missing geometry, stage coverage and datum differences preclude treating the whole Sutter system as one level pool. The subsequent diagnostics must preserve the same ledger intervals and must not fit an effective storage area to erase the residual.

Full results SHA256: `1e9c66a1adfd2a7d6f8c22e9d27eb3c5f34a847be23dc24d90a2f3c1f1ac8855`. The compact [result artifact](20261204-summary.json) retains all cases, signed volumes, source receipts and stage/edge diagnostics. The declared plan SHA256 is `850f17ab15b970cc9639a6b8ad41fe16ddbdad0f17774480564f1d4d1d09f906`. Thirteen focused tests passed locally and on the compute server.

## Remaining gap: post-result physical constraints

The separately labeled [diagnostics](20261204-diagnostics.json) combine the **previously frozen** mainstem width cases with BSL only after requiring exact equality of interval masks and the earlier flux volumes. No width, stage or flow is fitted to the remaining residual.

| Window | BSL upper residual | With p10 widths | With median widths | With p90 widths | Exterior residual, median widths |
|---|---:|---:|---:|---:|---:|
| April initialization | −22.67 | −13.10 | −12.38 | −10.62 | −8.64 |
| April release pulse | +21.96 | +2.39 | +0.87 | −2.76 | −12.94 |
| April storm | −36.55 | −43.79 | −44.40 | −45.78 | −69.04 |
| Full November | −60.79 | −54.48 | −53.93 | −52.71 | −49.12 |

Units are m³/s on the same support as the first table. The release-pulse upper balance becomes much smaller when observed mainstem storage is included. The storm balance becomes worse. Even full November retains roughly 53–54 m³/s with these section-width assumptions. They represent mainstem tangent storage, not Sutter, floodplain or tributary storage, and their quantiles are not proven spatial bounds. The transfer window has no prior exact-mask storage result and is explicitly left missing.

On the exact full-November ledger mask, BSL stage changes by −0.844 m and SB2 by −0.744 m; the corresponding transfer-mask changes are −0.838 and −0.652 m. SB1/SB3 do not cover every ledger interval and do not receive whole-mask changes. These differ substantially from whole-window stage changes, demonstrating why gapped flux integrals cannot be paired with arbitrary endpoint stages. No area or storage volume is inferred from these point observations.

**Tisdale is a controlled, potentially reversing connection.** Later DWR [project hydraulic design](https://water.ca.gov/-/media/DWR-Website/Web-Pages/Programs/Flood-Management/Flood-Projects/Tisdale-Weir/Tisdale-Weir-DEIR-App-C_TUFLOW-CEQA-Impacts-Analysis_508.pdf#page=52) uses a 33-ft-wide notch with invert 33 ft NAVD88; an earlier [engineering alternative](https://water.ca.gov/-/media/DWR-Website/Web-Pages/Programs/Flood-Management/Flood-Projects/Tisdale-Weir/Tisdale-Weir-DEIR-App-J_Engineering_Feasibility_Report_508.pdf#page=69) used a 34-ft notch elevation. Neither document is a certified 2026 as-built rating. The [fish-passage analysis](https://water.ca.gov/-/media/DWR-Website/Web-Pages/Programs/Flood-Management/Flood-Projects/Tisdale-Weir/Tisdale-Weir-DEIR-App-F_Fish-Passage-Tech-Memo_508.pdf#page=9) describes a downstream topographic control around 37 ft NAVD88: below it, an open notch can connect a ponded basin that subsequently drains back to the river, rather than supplying eastward throughflow. The [approved EIR discussion](https://water.ca.gov/-/media/DWR-Website/Web-Pages/Programs/Flood-Management/Flood-Projects/Tisdale-Weir/Tisdale-AFEIR_211007-ADA.pdf#page=167) describes seasonal gate closure and opening following overtopping, with operational exceptions and adaptive changes. This is design intent, not an observed 2026 gate log.

For a fully open 33-ft rectangular notch, specific energy gives the lossless envelope `Qmax = b sqrt(g) (2E/3)^(3/2)`, where `E` includes velocity head above the invert. Total energy elevations of 37, 40, 41 and 42 ft NAVD88 give ceilings of approximately 23.1, 53.4, 65.3 and 77.9 m³/s through the notch alone. Carrying 69.54 m³/s instantaneously would require at least 41.34 ft total energy elevation under these ideal assumptions. Gate restrictions, losses, tailwater and the downstream control can reduce flow. This is not a comparison against river stage alone, does not include overflow across the rest of the weir, and supplies **no actual November discharge** without valid head and operation observations.

**Karnak pumping can be material but is not measured here.** The [October 2026 project record](https://ceqanet.lci.ca.gov/2026060908/3) lists approximately 1,200 cfs for PP1, 700 cfs for PP3 and unused PP2. Their combined nominal 53.80 m³/s is 15.74 m³/s below the transfer-window deficit even if both operated continuously at the stated capacities. These approximate design capacities are not certified hydraulic maxima or actual pumping histories. Returns must also be paired with withdrawals from the same control volume; adding return water alone can double count irrigation circulation.

**Natomas Cross Canal warrants its own rainfall/runoff accounting.** Its historical [Placer watershed delineation](https://www.placer.ca.gov/DocumentCenter/View/1253/Cross-Canal-Watershed-Flood-Control-Plan-Volume1-Archived-PDF?bidId=#page=11) covers about 292 square miles. The remaining covered November deficit would equal about 81.4 mm of runoff over that whole area if assigned entirely to it. That is only a scale comparison, not a rainfall requirement, estimated flow or attribution: antecedent water, channel storage, imported irrigation and other sources remain possible. The next useful public-data test is actual areal rainfall and antecedent storage over that delineated basin, with an independently specified runoff model and held-out events.

A [DWR hydraulic-model report hosted by USBR](https://www.usbr.gov/mp/nepa/includes/documentShow.php?Doc_ID=30952#page=38) estimated Cross Canal inflow as 1.43 times Steelhead Creek, and its Feather/Sutter boundary reconstruction partly used Verona discharge. Those are historical modeling methods, **not independent observed boundaries for a Verona forecast contest**. They must not be imported as ground truth or used to hide this residual. Public searches did not establish a new measured 2026 Cross Canal or Sutter outlet hydrograph. The [RD1500 historical WDL record](https://wdl.water.ca.gov/WaterDataLibrary/StationDetails.aspx?Station=A02926&source=map) ends in 2003; current stage stations alone do not repair that gap.

## Topology and exclusions

- BSL includes Butte drainage and upper Sacramento bypass water. Adding Butte Creek, Moulton or Colusa weir discharge again would duplicate water. Tisdale enters below BSL and upstream of Wilkins; it remains a separate unknown exterior boundary. Sacramento Slough and lower-Feather Sutter connections become internal to the expanded volume. The historical [State Water Board mass-balance description](https://waterboards.ca.gov/waterrights/water_issues/programs/bay_delta/california_waterfix/exhibits/docs/swrcb_44.pdf) establishes this topology, not 2026 outlet observations.
- FSB is the renamed Boyd's Landing/Feather-above-Star-Bend gauge; FBL is a retired colocated record. Yuba water is already included. Bear joins downstream. Lower Bear `BPG` flow was discontinued in August 2025 because its rating was no longer maintained. Its stage cannot replace a current discharge measurement.
- Natomas Cross Canal enters above Verona; Natomas Main Drain is a different drainage system. The [USGS Cross Canal location](https://waterdata.usgs.gov/monitoring-location/USGS-384649121361501/) does not supply a current continuous hydrograph. Historical hydraulic studies used estimated runoff there; that estimate must not be relabeled as an observation.
- `MPS` is the mainstem Sacramento gauge at Meridian Pumps, not measured pumping discharge. `SB1`–`SB3` are stage stations at pumping-plant locations, not pump flow histories. `BSO`, `SSK` and `SBP` have retired flow records; current stage does not revive their ratings.
- Colusa drain storage, downstream drainage/returns, irrigation, Bear gauge-to-mouth inputs, Tisdale and Sutter storage remain unresolved. Capacity and river-budget residuals are never treated as actual new source time series.

The [source audit](source-audit.json) and [raw metadata archive](source-evidence.tar.gz) preserve eleven station pages, URLs, retrieval times and hashes. Design documents and contemporary operation records must be distinguished: DWR [announced Tisdale rehabilitation completion on November 17, 2026](https://water.ca.gov/News/News-Releases/2026/Nov-2026/Sacramento-Valley-Flood-Infrastructure-Project-Completed), but that announcement supplies neither a commissioning hydrograph nor an updated gate rating.

## Reproduce

Use the repository Python environment with NumPy, SciPy and adapter dependencies. The compute server run uses `/home/fdmr/venv/bin/python`. Fetching uses public network access; analysis is offline, bounded and CPU-only.

```sh
python tools/validation/river_budget_attribution/fetch.py OBSERVATIONS
python tools/validation/river_budget_attribution/run.py APRIL_DATA PRIOR_BYPASS_OBSERVATIONS OBSERVATIONS NEW_OUTPUT
python -m pytest python/tests/test_river_budget_attribution.py -q
python tools/validation/river_budget_attribution/diagnostics.py RESULTS_JSON OBSERVATIONS tools/validation/river_storage/results/20261204-storage.json NEW_DIAGNOSTIC_JSON
python -m pytest python/tests/test_river_attribution_diagnostics.py -q
```

The original compute run is retained under `/srv/fdmr-compute/research/river-salinity-20261204b/attribution-results`. It uses the immutable April input directory from the earlier river-budget job, the earlier `sacramento-bypass-20261204/observations` cache, and `river-salinity-20261204b/attribution-observations`. Choose a new output directory; the harness refuses to overwrite evidence.
