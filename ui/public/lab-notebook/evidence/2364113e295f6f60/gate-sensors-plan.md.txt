# Does the tide gate read the current at the right cross-section?

Registered on 29 December 2026 UTC before the indicated numerical trials.
Use the six historical development starts from the Bay hybrid research
archive, Sturgeon v2.1.3 with its guarded salt restart and unchanged eight
excluded sites. The 2026 archives begin on August 19, September 3, October 3
and 18 and November 2 at 08 UTC for 336 hours and November 19 at 12 UTC for
332 hours. Preserve observed boundary reconstructions and all external inputs
except the stated gate changes. No independent holdout. Leave the protected
reserve sealed. No production changes. Compare against the previous margin
control at identical observed times. These replays cannot establish skill on
a live 14-day forecast.

Use the data sources, clocks and checksum receipts of the gate audit. The
DWR operating events were inspected to motivate these tests. A post-issue
operation is never available to the issue-time control. The two outages
are separately identified. Hold the second out of any choices based on
the first. Both are part of a previously examined development period.
Apply logged changes at the first step ending at or after the event.
Use fixed UTC−8 for DSS and CDEC. Test fixed UTC−8 and daylight-aware local
Pacific time for the Excel workbook events independently of salt skill.
Run the daylight sensitivity only on cases where it changes inputs.

Field sources used in this study:

- [The October 2026 California station table, page 10](https://waterboards.ca.gov/waterrights/water_issues/programs/bay_delta/docs/2026/2026-fnl-bdplan-app-a.pdf#page=10) equates S71 with MSL at 38.0934, −121.8872. S72 is a separate site.
- [DWR's fish passage field evaluation, pages 24 and 28](https://www.waterboards.ca.gov/waterrights/water_issues/programs/bay_delta/deltaflow/docs/exhibits/nmfs/spprt_docs/nmfs_exh4_dwr_2002a.pdf#page=28) places S71 downstream. It also documents concentration of flow into the boat lock when radial gates close. That physical observation came from 2001. A control instrument failed in that test, so its timing cannot stand in for a current schedule.
- [Reclamation's facility description, page A-129](https://www.usbr.gov/mp/bdo/docs/ba-appendix-a-facility-descriptions.pdf#page=129) confirms that positive flow runs from east to west, into the marsh. This corroborated the National Steel sign check after it was completed. The opening threshold is 0.3 feet across the gate.
- [The earlier operating plan, page 109](https://www.usbr.gov/mp/cvo/OCAP/OCAP_6_30_04.pdf#page=109) locates a velocity meter about 300 feet upstream of the structure, with water levels on its two sides. These descriptions do not establish the present wiring or exact 2026 sensor coordinate.
- The [2022 aerial photograph](https://gis.wildlife.ca.gov/images/rest/services/Base_Remote_Sensing/NAIP_2022/ImageServer/exportImage?bbox=-121.893,38.089,-121.882,38.098&bboxSR=4326&imageSR=3857&size=820,850&format=jpg&f=image) shows two distinct paths. It cannot establish flow rates, underwater sensor locations or operating times.

The two existing named conditions read channel 512 velocity at 5,750
feet and head at 6,038 feet. The actual input channel is 7,234 feet
long. The velocity location is 1,484 feet before the outlet. The
head is 1,196 feet before the outlet. The recorded trigger values
remain unchanged. Move the calculation points in these fixed stages.

* Speed. Put the closing velocity measurement 300 feet before the outlet.
  Sample both velocity and wetted area at that section.
* Head. Compare the two water surfaces exactly at the gate faces.
* Both. Move the two readings together. Keep actuator timing, gate rules
  and channel geometry intact. Do not replace simulated pressure with
  future measurements.

Use the previously registered status-at-issue rule held forward for all
three alternatives. It uses full functioning radial width, which may
overstate effective area. Open all-period inputs are identities. Test
changes on all starts held in tidal mode. Keep the pre-issue controller
and water state untouched. Compare matched operation and original margin
references separately. Sensor-coordinate variants can use a validated
exact identity on cases with fully open gates.

Require a smaller mean National Steel flow RMSE and smaller absolute
mean-discharge bias on a majority of changed starts relative to the
matched operation. Report how many radial-open intervals and reversals
change. No clock choices or sensor offsets are fitted. The concentration
tests remain vetoes even on a useful hydraulic improvement.

Score the core marsh group at National Steel, Roaring River and Hunter Cut
plus Beldon Landing where available. Report Collinsville, Sherman Island
and the broader set of 43 station starts separately. Retain the historical
gauge positions in the main benchmark even when new evidence questions a
sample location. Report mean station-start RMSE in µS/cm and absolute
error, together with the fraction of wins. Audit net exchange and gross
transport at channel 512. National Steel discharge is a separate station
on 513 and can differ due to storage and branch flows. Use exact-clock
quarter-hourly NSL observations with plausible units and blank quality
flags, if supported. Preserve raw sensor support, report missing intervals
and avoid making a signed comparison until flow orientation is supported.
Use the same broad regional guardrails as the preceding research, including
day bands, worst losses, four flow checks, DSM2 QUAL on matching dates and
holding the last reading. Preserve adverse changes even for measured
operation. Require nonnegative, finite concentration and tracer remainder
below 1 part per million. Require the no-edit control to reproduce previous
salinity to 1e-5 µS/cm. Hold untested alternatives or failed cases open.
Do not select a research change unless mean marsh RMSE and whole-network
mean improve, a majority of supported marsh comparisons improve, all broad
hydraulic and salt screens pass, and supported NSL discharge error is no
worse. A log-only improvement does not justify adjusting a forecast.
