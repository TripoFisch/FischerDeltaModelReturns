# Sacramento budget follow-up: gate evidence, no invented discharge

This bounded follow-up found **actual 2026 Knights Landing gate telemetry and paired local stages**, but it did not find a qualified new discharge or storage term. Native aggregation does not explain the November deficit: on the unchanged 246-hour mask, the old median-storage upper residual is **-57.568 m³/s**, versus **-57.546** with native left holds and **-57.589** with native right holds. Neither operator is selected or promoted. No production change or predictive improvement is claimed.

The [protocol](plan.json) was [frozen](freeze.json) at **2026-12-06 03:51:42 UTC**, SHA256 `ba0767c2d22d51bca8c15a37fdd95bd621af9d2745a15d6dd75b9da50f7e3b81`. The five original April/November masks and old outcomes were already known. A separate [gate protocol](gate-protocol.json) was recorded at **03:57:51 UTC**, before retrieving gate values. These are retrospective accounting checks on exposed events, not an independent event or as-issued forecast.

## What is new

- [CDEC KLG metadata](https://cdec.water.ca.gov/dynamicapp/staMeta?station_id=KLG) identifies ten gate-opening channels, sensors 211–220, and defines 0% and 100% as fully closed and fully open. The two original responses contain 26,890 April rows and 20,170 November rows. Several gates change repeatedly; not all ten channels are usable.
- Gate 1 is invalid at all but one April timestamp and throughout November. Values outside 0–100%, including -1, -4 and 101, are preserved and rejected; none is clipped to closed or open. The frozen complete-ten-channel classification is therefore unknown on every original interval. That does **not** erase the usable individual channels. On all 991 November-transfer endpoints, gates 3, 5, 6, 7, 8 and 9 are positive, while gates 4 and 10 report zero. Gate 2 has 172 invalid endpoints and gate 1 has 991. These are sensor readings, not verified discharge or flap position.
- KLG and KNL both supply complete stage samples in the requested periods. KLG has no explicit current vertical reference in its retrieved metadata; KNL reports a USED reference. Historical offsets and inverts cannot establish the dated 2026 common reference needed for a hydraulic head calculation.
- [WDL A02945](https://wdl.water.ca.gov/WaterDataLibrary/StationDetails.aspx?Station=A02945&source=map) ends its raw KLG flow record in 2012 and daily flow in 2018. [WDL A02925](https://wdl.water.ca.gov/WaterDataLibrary/StationDetails.aspx?Station=A02925&source=map) ends Sacramento Slough flow in 2011. Current CDEC SSK/SBP metadata also reports discontinued flow. Neither can supply the missing 2026 direct boundary.

The retained primary 2015 KLOG technical memo explains why gate position alone is insufficient. Historic discharge was calculated from gate/flap settings and the head difference. The riverside slides could remain closed while active flap gates allowed outflow. Its historical head-loss calibration and surveyed inverts are not a current independent flow measurement. We neither convert an opening percentage into flow nor assume a reported closed slide proves zero exchange.

## Accounting checks

The upper ledger remains Wilkins + lower Feather + Bear + Colusa Drain - Ridge Cut - Big Notch + Butte Slough - Verona. Colusa Drain is upstream at Highway 20, separate from the Knights Landing outfall. Replacing the expanded Colusa boundary with actual outfall flow would change the control volume; adding both would double-count water. Similarly, Sacramento Slough is internal to the expanded Sutter volume. Natomas irrigation diversions are withdrawals, not measured returns.

The compact [native inputs](evidence/prepared.json.gz) preserve original source values, invalid knots, gap limits, quality records, paths and hashes. Every native span is split at its real knots; left/right holds use its original endpoint values even when an old budget interval clips that span. Missing support fails the full-mask case. All 40 original signed upper volumes reproduce exactly, and internal Verona cancellation remains below `1e-5 m³` in every case.

All zero/p10/median/p90 old storage cases, all three reaches and all five masks remain in [results](evidence/run1/results.json). These widths remain old gauge-section sensitivities, not surveyed connected storage or uncertainty bounds. The left/right cases are temporal-representation diagnostics, not statistical or physical error bounds. All 60 worsening operator/storage/reach comparisons are retained.

Separate fixed shifts (-1 hour, -15 minutes, zero, +15 minutes, +1 hour) test FSB, CDR, RCS, FWB and BSL. Of 125 source/window/shift cases, 77 retain the entire original mask and 48 fail support. None is rescued by trimming. In November transfer the fully supported nonzero CDR/BSL changes stay within 0.064 m³/s; FSB and RCS shifts fail full support, so this does not bound their missing cases. See [RESULTS](RESULTS.md).

## Reproduce

From the repository root, the public arithmetic audit is read-only and prints its receipt without modifying the retained experiment:

```sh
python tools/validation/sacramento_budget_followup/audit.py tools/validation/sacramento_budget_followup/evidence
python python/tests/test_sacramento_budget_followup.py
```

On Linux with Python 3, unpack into a fresh directory:

```sh
mkdir /tmp/sacramento-followup-replay
tar -xzf analysis-source.tar.gz -C /tmp/sacramento-followup-replay
tar -xzf source-evidence.tar.gz -C /tmp/sacramento-followup-replay
cp evidence/prepared.json.gz /tmp/sacramento-followup-replay/
python /tmp/sacramento-followup-replay/source/run.py /tmp/sacramento-followup-replay
python audit.py /tmp/sacramento-followup-replay
python inventory.py /tmp/sacramento-followup-replay
python ../../../python/tests/test_sacramento_budget_followup.py
```

Run these commands from this experiment directory within the repository. The prepared input permits offline numerical reproduction without the old large SQLite archives. `prepare.py` records their exact compute paths and verifies their original hashes when rebuilding from those archives. [Source audit](source-audit.json), [manifest](evidence/manifest.json), [compute receipt](evidence/execution.json) and [journal](evidence/execution.log) preserve evidence and failures.

Nine focused tests pass locally and on compute. The separate [scalar audit](evidence/run1/independent-audit.json), importing no producer code, passes 684 checks on all five masks, source/operator volumes, clock support and cancellation. Compute used one CPU, 5 GiB, zero swap and one numerical thread inside `fdmr-research-hour.slice`; the numerical process used 1.107 CPU seconds. The full original raw replies are in the compact source archive, each public file below 8 MB.

## Decision

Retain the conservation ledger and new operational evidence. The next measurable package is a dated common-reference tie for KLG/KNL, documented channel-to-slide/flap mapping, and independently checked contemporary gate discharge/rating or connected stage–volume geometry. No single missing gate channel, guessed offset, historical rating or operating capacity is replaced by an invented value. No new independent event was eligible, and the old lower-reach and April-storm harms remain.
