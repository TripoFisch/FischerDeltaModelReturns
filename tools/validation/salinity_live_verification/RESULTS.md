# First elapsed salinity verification

The CDEC response was actually received **2026-12-06 03:57:09 UTC**, for targets no later than **03:45 UTC**. Three quarter-hour target timestamps had elapsed: 24 possible station-times. Only **seven observations** passed fixed QA. They cover **03:15–03:30 UTC**, or 15–30 minutes of lead. This is an initial observation-availability check, not evidence of general forecast skill.

The original baseline capture supports only **two ANH pairs**. The supplemental pre-origin baseline capture supports **seven pairs at four sites**. The forecast, baseline and receipt hashes remain unchanged. The same frozen three physical branches are scored separately on each version's common mask.

| Baseline version / region | Pairs | Free MAE | Once-initialized MAE | Native-boundary MAE | Persistence MAE | 24 h repeat MAE | 25 h mean MAE |
|---|---:|---:|---:|---:|---:|---:|---:|
| Original store / all (ANH only) | 2 | 166.977 | 292.257 | 166.977 | 677.500 | 422.000 | 310.093 |
| Supplemental primary / all | 7 | 368.288 | 372.054 | 368.288 | 405.571 | 303.429 | 227.758 |
| Supplemental primary / western | 3 | 726.701 | 642.595 | 726.701 | 648.667 | 410.667 | 217.375 |
| Supplemental primary / interior | 4 | 99.479 | 169.148 | 99.479 | 223.250 | 223.000 | 235.546 |

Errors are µS/cm. These rows have different supports and must not be compared as if they were a controlled change in forecast quality. Native and free predictions coincide on this short verified prefix; there is no observed native-boundary improvement here.

| Site | Supplemental common pairs | Exact UTC targets | Once versus free |
|---|---:|---|---|
| OBI | 2 | 03:15, 03:30 | MAE worsens 31.980 → 46.038 |
| CSE | 2 | 03:15, 03:30 | MAE improves 977.525 → 864.857 |
| EMM | 1 | 03:15 | Absolute error improves 225.053 → 198.071 |
| ANH | 2 | 03:15, 03:30 | MAE worsens 166.977 → 292.257 |
| MDM, PPT, PCT, JER | 0 | None | No comparison |

The provider returned no MDM or JER rows in this vintage. PPT and PCT target rows were missing/out of range; some newer target rows at other stations were likewise unavailable. All raw flags, missing values and normalized decisions are retained. The endpoint probe is a separate earlier retrieval, not silently substituted into this scored vintage.

The original comparison contains **63**, and the supplemental comparison **204**, positive MAE harm records across overlapping group/lead panels and branch/control comparisons. These are not counts of independent events. All are retained in the versioned JSON files. Initialization worsens aggregate supplemental MAE by 3.766 µS/cm and worsens both OBI and ANH. Although the western initialization error decreases on three pairs, the 25-hour mean is substantially better there. OBI persistence also beats every physical branch. No candidate is promoted.

**Zero daily means** qualify. All current support lies in day 1; days 4–7 and 8–14 are unobserved, and the apparent day-1/days-1–3/all panels reuse the same tiny sample. Storm status is unclassified, with no outcome-selected storm panel. **1,265 target timestamps / 10,120 station-times remain unelapsed** in the frozen horizon; 17 of the 24 elapsed station-times lack accepted observations. The missing final 19-hour forecast tail remains unavailable.

The one-shot compute job succeeded, and an independent read-only raw-row/scalar audit passed **31,815 checks**, including all 396 panels and 267 harm records. Eleven focused tests and Ruff F/E9 pass. A finite hourly service proposal is included for review after merge to main; it has not been installed. The earlier prospective package and all frozen inputs remain untouched.

A subsequent execution-only repair enforces one code/QA identity across all hours and interrupted attempts before network work. The initial executed source is preserved; prediction bytes, raw observations and numerical receipts are unchanged. The future deployment proposal uses a fresh v2 root, with four additional version-boundary regression cases. No new capture was fetched for this repair.
