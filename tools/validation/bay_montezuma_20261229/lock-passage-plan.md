# What water does a sample beside the boat lock represent?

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

In the existing tracer, a sample close to the end of a reach blends
the cell center with the junction. When flow narrows to the boat lock
that mean may poorly represent the water near the bank, even on the
correct side of the gates. Simulate a small sampling volume. Do not
create an extra physical reservoir or feed any values back into the
water or the salt. Reuse the verified no-edit hydraulic water only,
with the identical prior guarded tracer. No gate operation is adjusted.

Freeze all operators without using the observed errors. Compare the
existing point and the downstream point with these alternatives using
the same measured observations.

1. Read the first downstream tracer cell mean. No interpolation with
   the common junction.
2. Track a mixed sampling volume covering the first 100 feet downstream.
   Estimate volume from the instantaneous mean area of 513. For positive
   flow use the last cell on 512 as donor and on reverse use the first
   cell on 513. Replace a fraction 1 − exp(−|Q| Δt / volume) every five
   minutes, using actual gate-end flow. With zero flow retain the sample.
3. Test a concentrated passage hypothesis. When all radial gates are
   closed restrict the sampled moving fraction of area to 7%, the
   historical cross-sectional fraction available to the lock. Expand
   toward full width with the actual positive-direction radial setting.
   Preserve the same initial downstream cell reading for both lagged
   samples. This is an observation hypothesis only. Never interpret
   the 7% as measured modern fish passage or subgrid flow.
4. As a high-risk alternative, carry a finite train of ten equal
   subvolumes over the same 100 feet with reversible donor advection.
   Limit the transported volume at the boundaries to the modeled
   displacement. Full replacement is allowed when displacement exceeds
   the train volume. Use exact overlap weights and keep the sample
   farthest from the gates. Check mirrored directions, non-negativity,
   tracer range, full turnover, stationary rest and inventory closure.

Require the unedited point to match its prior result within 1e−5 µS/cm,
model salt remainder below one part per million and all samples bounded
by the donor history. Report RMSE and MAE by site-start, day band,
mean bias, shift after dropping the most influential reading and ±3%
measurement stress, which is a sensitivity rather than a claimed sensor
accuracy. Require a majority of starts improved versus both existing points,
reduced mean RMSE, MAE and second-week RMSE, no worsening above 5% on a
supported day band (at least 24 samples) and no loss of wins against holding.
Any favorable result remains a sampling hypothesis pending current field
verification. No change to gate forcing, the physical salt inventory,
operational observation mapping or the wider benchmark.
