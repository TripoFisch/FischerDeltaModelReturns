# Sturgeon benchmark reruns · 25 December 2026

[Release 2.1.0](../../../docs/release-2.1.0.md) includes the [eighteenth review](eighteenth/README.md) and all earlier results. The scorecard has 18 green, 8 amber and no red rows. The [seventeenth review](seventeenth/README.md) supplied the retained Rotterdam replay. Follow the [current methods](eighteenth/methods.md) to run the preferred methods. The latest three experiments remain unpromoted.

## Forecast checks on 26 December

The [high-flow fork check](twentythird/README.md) tests the hydraulic length of the lake approach and parallel routes through the Wax Lake fan. It includes 98 previously unscored high-flow days.

The [channel and clock audit](twentieth/README.md) records the route repairs, two hydraulic changes, the 2011 flood replay and the first four tidal forecast comparisons. These checks do not change the historical grades.

The [Atchafalaya outlet check](twentyfirst/README.md) covers the Wax Lake section and steady start selected on December 26. It compares both outlets, total flow, water levels and the daily split. The older route audit describes the files before this hydraulic update.

The [second outlet check and Morganza replay](twentysecond/README.md) follow that comparison. They test the remaining Wax Lake deficit on five additional periods and the effect of the May 2011 diversion on both outlets.

## Earlier reviews

The [tenth review](tenth/README.md) promotes new historical methods for Rotterdam and Benicia after 217 tides and 17 conductivity periods. The wider Raritan Bay grid still reverses the observed peak order. Run `python tenth/run_tenth.py preferred rotterdam may25nl` or `python tenth/run_tenth.py preferred benicia jun25bay` with the archives. The [previous review](ninth/README.md) covers salt peaks and storm momentum. The [second review](second/README.md) records the Columbia promotion and the Mississippi and Zeeland release. The results below preserve the initial comparison before deployment.

This review covers the eight amber and two red rows on the [v2.0.0 scorecard](https://tripofisch.com/sturgeon/). The comparison starts at [a7d7dea](https://github.com/TripoFisch/FischerDeltaModelReturns/tree/a7d7deafc085d00ae626e831176a8cc961ec7a6d). All ten rows have new runs. The release grades and production forecasts remain unchanged. These are retrospective experiments for an educational model. They do not establish operational forecast skill.

## Where we stand

| Original row | Strongest result from this run | Decision |
| --- | --- | --- |
| Amber · Mississippi | Belle Chasse flow error fell 85%, from 4,586 to 670 m³/s | Keep the normally closed spillway. Check flood operations separately. |
| Amber · Bosporus | Correcting wind direction exposed a real response. Deep exchange still misses its target. | Keep the vector and profile checks. Hold the drag change. |
| Red · Bay–Delta | Benicia lower sensor improved under form drag, but the upper sensor and autumn lower sensor got worse. | Hold. Survey the sill and monitoring cross-section together. |
| Red · Lekhaven and Lake 658 | Actual chloride records give mixed results. Two independent fish mechanisms fit equally well. | Split the evidence. Neither mechanism is identified. |
| Amber · Columbia | Median centered stage error fell from 15.3 to 8.6 cm. Three-hour drifter error fell 22%. | Keep the roughness change on this branch. Check forecast leads before regrading. |
| Amber · Puget tides | Median error fell from 20.9 to 16.2 cm. A more localized change gave 19.6 cm. | The regional change alters freshwater routing. Keep both trials separate. |
| Amber · Skagit and Zeeland | Tagged freshwater and bulk flow now have separate measurements. A missing barrier trigger was repaired. | Keep the trigger. Earlier warning needs a better reopening rule. |
| Amber · Two Kills | The better velocity calculation depends on which current meter is being scored. | Retain site-specific comparisons. Recheck the survey at the junction. |
| Amber · Sandy | Wind setup reduced peak error only 1.5 cm. Timing stayed 30 minutes late. | Hold. Require continuous crest data. |
| Amber · Newark SF₆ | Correcting the release end improved the tracer front but slowed flushing. | Keep the release correction and signed measurements. Hold the mixing change. |

Errors below are root mean square errors (RMSE) unless specified. Centered errors remove each series mean. Signs, units and denominators matter. Several published rows combine different physical quantities. A better measurement in one column does not qualify the whole row for a new grade.

## 1. Mississippi–Atchafalaya

The old channel let an average **4,426 m³/s** leave the main stem through Bonnet Carré. Its ordinary state is closed. I replaced the open connection with a metered structure. The configuration accepts explicit opening intervals and partial fractions. The default calendar is empty. [USACE operation history](https://www.mvn.usace.army.mil/About/Projects/Mississippi-River/Bonnet-Carre-Spillway-Overview/Historic-Operation-of-Bonnet-Carre/) documents the exceptional events. No live gate feed is implied. The old width and approximate sill and coefficient are unsuitable for certifying an open-event discharge.

| Gauge | Matched samples | Old channel | Closed gate | Longer spin-up and surveyed shape trial |
| --- | --- | --- | --- | --- |
| Belle Chasse | 1,344 | 4,586 | 670 | 673 |
| Wax Lake Outlet | 1,344 | 1,617 | 1,617 | 1,046 |
| Morgan City | 1,276 | 646 | 646 | 466 |

The first two comparisons use the same two-day warm-up and December 11–25 UTC window. The last uses eight days and tapers widths and depths from 141 Wax Lake and 214 Morgan City field visits toward neighboring sections. It assumes a common +1 m stage. The separate eight-day control is in the results. A single gauge cross-section cannot establish the rest of an outlet. Wax Lake remains substantially underpredicted.

Five [USGS](https://api.waterdata.usgs.gov/ogcapi/v0/collections/continuous) discharge series and three [NOAA](https://tidesandcurrents.noaa.gov/) level series had 94.9–100% coverage. On 1,216 common river samples, Simmesport divided by Simmesport plus Baton Rouge was 29.87%. Combined outlets exceeded Simmesport by 3.87%. These are provisional station comparisons. The six-hour lag chosen December 6–10 worsened later daily error from 519 to 557 m³/s. It was rejected.

The [2011 daily records](https://api.waterdata.usgs.gov/ogcapi/v0/collections/daily) give 88–91 days per station in April–June. The May split proxy rose from 30.91% early to 32.53% late. An operated flood simulation still requires the historical opening schedule and a calibrated rating curve.

## 2. Bosporus

The old 14 m/s wind was eastward against faces aimed due south, giving zero along-channel stress. The new replay converts meteorological bearings to east and north components, maps the strait bends, references the layer interface to each free surface and sets distinct salinities at the ends. The 39 m and 14 m upper thicknesses and endmember salinities are independent constraints from [Jarosz and colleagues](https://agupubs.onlinelibrary.wiley.com/doi/full/10.1029/2010JC006861) and the [Bosphorus field study](https://www.sciencedirect.com/science/article/pii/S0029801805002623). They were not collected simultaneously with this idealized forcing.

| Last 12-hour mean at 0.30 m head | Upper southward m³/s | Lower northward m³/s |
| --- | --- | --- |
| Published configuration, calm | 24,901 | −47,356 |
| Wind correction alone, southwest wind | 22,404 | −45,341 |
| Mapped faces and observed end profiles, calm | 23,374 | −1,099 |
| Same profiles with southwest wind | 21,086 | −655 |
| Same profiles with northeast wind | 25,260 | −1,218 |
| Interfacial drag 0.001 instead of 0.0022, calm | 24,539 | 853 |
| Regional targets | 19,000 | 9,500 |

A smaller drag restored counterflow in both wind directions and after a week. Even the lowest drag tested produced only 4,519 m³/s northward in calm conditions. Halving the output step and extending the run to a week did not remove the deficit. All 37 experiments closed water and salt budgets within 10⁻¹⁰ relative error. No southwest-wind surface reversal was established. Next use simultaneous end pressure, salinity and velocity sections through a reversal.

## 3. Benicia and Port Chicago

**Correction to the earlier plan**. The 19,304 figure in the archived C100C table is a lower-sensor error, not mean modeled conductivity. The new baseline's late mean is 10,447 versus 1,542 observed, in µS/cm. Its late error is 19,301. The table uses the same vertical interpolation and sensor pairs in each row. The flood window is February 1–15, 2024. Autumn is November 23–December 7, 2026. Each has 1,344 samples per sensor, including 480 in the last five days.

| Trial in µS/cm | Flood lower last five days | Flood lower | Flood upper | Autumn lower | Autumn upper |
| --- | --- | --- | --- | --- | --- |
| Compound trench | 19,301 | 14,066 | 5,827 | 7,213 | 8,982 |
| Rectangular control | 12,337 | 9,555 | 5,188 | 8,129 | 6,921 |
| Geometry form drag | 8,729 | 8,229 | 8,578 | 11,072 | 8,613 |
| C134 extra exchange | 21,286 | 15,120 | 5,913 | 7,851 | 9,336 |
| C149 deep-slot entrainment | 17,945 | 13,374 | 6,139 | 13,877 | 7,786 |

The modeled monitoring cell has a −14 m bed. The upper mount is 71 ft (21.6 m) above the bed. The original model scales both heights to the water column. Moving the sampler to the adjacent deeper cell at the actual heights made the late flood lower error 28,404 µS/cm. That location was rejected. The next correction needs matching bed datum, mount coordinates and a cross-section that resolves the deep channel, followed by both sensors and inland checks.

Port Chicago's separate stage comparison returned 14 cm centered error for the rectangular reach and 15 cm with the surveyed stage-area curve. The 7.2 cm NOAA number is a historical reference only. No contemporaneous 3D series was substituted.

## 4. Lekhaven and Lake 658

### Rotterdam chloride

C135 prescribed its own comparison curves, seeded the harbor from those targets and scaled some predictions. The new 44-cell comparison starts independently, drives water levels from Hoek van Holland and Krimpen aan de Lek, uses three measured ocean chloride depths and scores [Rijkswaterstaat](https://waterinfo.rws.nl/) records directly. Each ten-day run uses the first two days for warm-up. Concentrations are mg/L. The two right columns compare the same open deep port with and without conservative dock exchange.

| Start and event | Matched samples at 2.5 / 7 m | River only, 2.5 / 7 m | River with dock, 2.5 / 7 m |
| --- | --- | --- | --- |
| October 1, 2022 | 1,143 / 1,143 | 1,046 / 1,337 | 1,020 / 1,307 |
| December 15, 2023 · Pia | 1,152 / 1,152 | 964 / 1,018 | 772 / 1,053 |
| November 24, 2026 | 1,152 / 1,151 | 845 / 1,250 | 843 / 1,248 |

The two-way exchange conserves salt to within 10⁻⁶ PSU·m³ per transfer. Strong shear warnings persist throughout the layered calculation. The October mouth forcing includes interpolations across gaps up to 100 minutes. No missing observation is scored. The 5 m sensor, Spijkenisse depth checks, alternate dock readouts and both port choices are retained. A measured branch-flow boundary and a stable vertical solution are needed before adopting the dock model.

### Lake 658

The previous spawning comparison also changed elimination. I held diet and training years fixed (2002–07), varied each factor independently and rescored 535 mm whitefish in 2008–15. Inputs come from the repository's field series.

| Elimination at 10 °C per day | Spawning loss | Error ng/g | Bias ng/g | Decline versus 38% observed |
| --- | --- | --- | --- | --- |
| 0.00022 | 0% | 20.29 | +15.81 | 32.1% |
| 0.00022 | 6.5% | 12.97 | +2.76 | 46.4% |
| 0.00042 | 0% | 12.89 | +0.45 | 50.4% |
| 0.00042 | 6.5% | 16.36 | −9.32 | 59.6% |

The two single changes differ by only 0.08 ng/g and both overpredict decline. The separate equal-weight 16-pike comparison reduced recapture ratio error from 0.960 to 0.464 in the combined trial, while population recovery error grew from 26.84 to 31.97 ng/g. Independent spawning burden measurements or new recaptures are needed to choose a mechanism.

## 5–6. Columbia and Puget tides

I selected one network-wide Manning roughness per region on November 24–December 8 and withheld December 11–25 UTC. For each period, two days precede scoring. Each station uses the same 1,344 quarter-hour timestamps for each comparison. Gaps over 30 minutes in scoring series are excluded. The models are forced by observed boundaries. The NOAA SSCOFS comparison uses the matched model archive with unknown issue leads. Puget's comparator is the observed Port Townsend boundary. The two comparisons answer different questions.

| Station | Reference configuration cm | Trial cm | SSCOFS cm |
| --- | --- | --- | --- |
| Astoria | 14.55 | 8.91 | 12.4 |
| Skamokawa | 14.62 | 8.40 | 12.4 |
| TEMCO Kalama Terminal | 16.49 | 8.63 | 13.5 |
| St. Helens | 16.04 | 8.61 | 14.2 |
| Seattle | 20.79 | 16.20 | — |
| Tacoma | 20.89 | 15.87 | — |
| Bremerton | 29.49 | 24.04 | — |

**Columbia.** The change from 0.026 to 0.020 reduced median centered error by 6.7 cm. The matched SSCOFS median was 12.97 cm. In 2,000 paired whole-day resamples, the middle 95% of the trial-minus-SSCOFS differences ranged from −6.0 to −1.9 cm. That interval describes this fortnight only. In the independent [2013 USGS drifter release](https://www.sciencebase.gov/catalog/item/5907955fe4b0fc4e448eb011), C142's depth-averaged 2D trial reduced three-hour deployment-grouped error from 1,666 to 1,293 m. Both beat the initial-velocity extrapolation on 8 of 10 tracks at three hours. Neither beat it at the shorter 15, 30 or 60 minute horizons. C142 uses its documented Astoria tide proxy.

**Puget.** Raising roughness everywhere from 0.025 to 0.031 reduced median centered error by 4.7 cm. The middle 95% of paired daily changes was −5.5 to −4.0 cm. It also reduced export through Deception Pass. Limiting the change to the two main-basin reaches, Rich Passage and Tacoma Narrows gave 22.7 vs 24.4 cm earlier and 19.6 vs 20.9 cm later. I explored this option after viewing the holdout, so it still needs a fresh test period. The separate C145 idealized dye case retains all three Cherry Street passages. Olympia is excluded for lack of a comparable series.

## 7. Skagit freshwater and Storm Pia

**Skagit.** The earlier split used net depth-integrated flow. I added a conservative tracer and counted the mass leaving each end at every transport substep. A one-day pulse enters at Mount Vernon. Water crossing the downstream end of either passage cannot reintroduce tracer. The four reaches include both forks, both exits and the Padilla flats pool. A 14-day experiment measures conditional first exits.

| Configuration | North among earlier exits | North among later exits | Still inside at day 14, later |
| --- | --- | --- | --- |
| Original | 27.3% | 28.1% | 79.7% |
| Region-wide roughness | 23.4% | 24.5% | 81.6% |
| Four local reaches | 28.2% | 28.9% | 79.8% |

The relative mass residual is below 10⁻¹⁰. The literature's surface-layer range of 28–38% is a different quantity. A longer release experiment with layer-resolved observations is needed. C145's hard-coded surface percentages are excluded from this judgment.

**Zeeland.** The driver supplied interior station levels to the gates but omitted exterior stage-only triggers. It now passes the prescribed boundary level at each step. The measured Roompot Buiten peak was 3.27 m NAP. The [official Storm Pia report, section 6.2](https://waterberichtgeving.rws.nl/data/579-25-sr101_stormvloedrapport_pia_met_bijlagen.pdf#page=27) gives a 10:11 CET warning on December 21, 2023 for a 3.20 m crest at 21:50. I used the actual issue and forecast times, then tested an assumed three-hour lead. The lead is an experiment. No live warning ingestion is configured.

| Control | First shut UTC on Dec 21 | Roompot inside cm | Stavenisse cm | Marollegat cm |
| --- | --- | --- | --- | --- |
| Missing trigger or always open | Never | 53.8 | 54.9 | 95.3 |
| Configured 2.75 m stage | 19:20 | 30.6 | 31.0 | 86.1 |
| Issued warning and lead | 17:50 | 43.2 | 50.3 | 93.5 |

Both closing cases had zero computed closed-gate discharge. The forecast trial remained closed too long. The stage case reached 2.39 m inside versus 1.83 m measured. The ordinary November 24–December 8 replay did not close and gave 18.3, 59.1 and 118.3 cm at these three sites. The old Stavenisse figure of 11.35 cm did not reproduce. Downstream channel sections are borrowed from the Western Scheldt. Obtain local bathymetry and storage curves before changing the trip rule again. The evidence identifies four missing remote inflow sites that used C147E fallback assumptions during Pia.

## 8. New York current meters

I used NOAA current bins 4 and 2, projected onto ebb bearings 75° and 200° respectively. Section placement uses the coordinates on the named reach. At the entrance, unconstrained nearest-line matching would jump to Shooters–Bergen. The operator weights were bounded between section mean and dredged core, selected November 23–December 7 and held fixed December 11–25.

| Current meter | Matched n | Old section mean / core | Located section mean / core | Located ebb / flood using selected operator |
| --- | --- | --- | --- | --- |
| Kill Van Kull n06010 | 4,022 | 19.9 / 16.4 | 26.1 / 17.2 | 16.9 / 17.5 |
| Newark entrance n07010 | 4,020 | 16.0 / 21.8 | 17.5 / 25.4 | 17.8 / 17.3 |

All values are cm/s. The old section indices were 7 and 1. The new indices were 9 and 0. Reconstructed section discharge agreed with input discharge within 10⁻⁹ m³/s. The core profile helps at Kill Van Kull, while the local mean works better at Newark. Both located operators scored worse than their old counterparts. Check bank shelter and along-channel interpolation before promoting them.

## 9. Sandy and January 2024

The current network's unadjusted South Amboy crest was **3.727 m versus 4.087 m** and 30 minutes late. A wind stress estimate projected along both Raritan Bay reaches raised it to 3.742 m. The rising and falling 20 cm shoulders were still about 39 minutes late. The calculation uses the Kings Point wind series because Sandy Hook stopped reporting before the crest. It is a sensitivity test with no feedback into the hydraulic solver.

Keansburg had a 24-hour gap over Sandy's crest. The corrected score excludes that peak and all observation gaps over 12 minutes. South Amboy has 216 valid pairs. At Keansburg in January 2024, 1,921 pairs gave 6.91 cm without and 6.15 cm with wind setup. USGS returned no January South Amboy series for the tested parameters. The site that matters most is still unverified in the second storm. Retain the raw C102 reproduction for comparison and use setup.json for gap-aware scores.

## 10. Newark Bay tracer

The network orders Newark Bay North from mid-bay toward Kearny Point. The former experiment loaded the first 40% of cells, placing the tracer at the opposite end of that reach. C119 and C130 now locate the release from the named endpoint and start on the correct side of the interval boundary. The run uses the July 14, 2002 release time, 0.94 mol dissolved, observed tides, archived winds, USGS daily flows and a documented Bronx fallback. Signed front slopes and flow–concentration covariance are retained.

| 18-box comparison | Normalized surface error | Flushing per day | Signed front km/day |
| --- | --- | --- | --- |
| Former release and imposed pulse | 0.0686 | 0.0579 | 0.077 |
| Former release and measured daily flow | 0.0687 | 0.0576 | 0.077 |
| Corrected release and daily flow | 0.0558 | 0.0464 | 0.307 |
| Corrected release with extra mixing | 0.0558 | 0.0458 | 0.189 |
| Field targets | — | 0.13 ± 0.02 | 1.60 ± 0.47 |

The corrected release exported about +0.006 mol toward Arthur Kill. Mean flow contributed −0.070 mol, nearly canceling the +0.076 mol covariance contribution. Conservative closure was within 10⁻⁸ mol. The earlier 0.108/day score was from a different comparison and is not reproduced by this 18-box replay. Next measure layer-specific transport at Shooters Island and validate against independent transects before increasing dispersion.

## Evidence and reproduction

The [42 result files](evidence/) include the controls, trials and negative findings. Measurements are in UTC unless an event description specifies local time. The date ranges for stage and discharge end at midnight on the last date. Observation quality qualifiers and fetch times are retained in the frozen gauge snapshot. Provisional records can change. The longest remaining interpolated input gaps in the later tidal comparison are 7 hours on Columbia flow and 9.75 hours on a Puget tributary. The narrower 30-minute limit applies to scoring. These tests do not execute a new production forecast cycle.

- **Data.** The companion Sturgeon-replay-inputs.zip contains the frozen station tables, agency responses, 2013 USGS tracks and SHA-256 inventory. Extract it outside the checkout and set FDMR_EVIDENCE_ROOT to the absolute path of the extracted checks-data directory. The snapshot contains public observations. No operational credentials are required. The model uses [USGS Water Data](https://api.waterdata.usgs.gov/), [NOAA CO-OPS](https://api.tidesandcurrents.noaa.gov/api/prod/), [CDEC](https://cdec.water.ca.gov/) and [Rijkswaterstaat](https://waterinfo.rws.nl/) inputs. Series absent at the requested station are called out above or in the applicable result file.
- **Environment.** Run from the model repository root with the Python package, h5py, NumPy and the project's compiled fdmr_py extension installed. Use a checkout containing a7d7dea for the old Mississippi configuration. Set FDMR_RESULTS to a fresh directory when comparing a rerun to the checked-in evidence.
- **Full replay.** Run `python tools/validation/scorecard_20261225/rerun.py`. The Benicia cases dominate run time. To rerun a subset, append one or more group names from `--help`. The older C102 and C105 outputs are controls. Use setup.json and kills.json for the new tests.
- **Verification.** Run `python tools/validation/scorecard_20261225/verify.py` with the same FDMR_RESULTS to check pairing, budget closure, sensor coverage and control assumptions. Unset FDMR_RESULTS to check the archived results. These checks do not assign grades.
- **Release boundary.** The branch changes the ordinary Bonnet Carré connection, makes exterior stage triggers available, adds an optional peak notice and boundary export accounting, and changes Columbia roughness. The other parameter trials remain isolated. No production model, website score, or forecast archive was replaced.
