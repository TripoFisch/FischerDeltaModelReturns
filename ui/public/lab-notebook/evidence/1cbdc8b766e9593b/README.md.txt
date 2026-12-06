# Sacramento budget closure: new operations records, unresolved water gap

Actual Natomas diversion observations are publicly available. Their missing November tail, ambiguous clock and meter quality prevent adding them to the existing exact-mask budget. No newly qualified Sutter/Natomas return or connected-storage term was found in this bounded search, and no production parameter changed.

The unchanged median mainstem storage case leaves **50.982 million m3** unexplained in the November transfer upper budget (**-57.568 m3/s**, 246 covered hours). Combining that case with the earlier adverse **+/-5% measured-boundary scenario** gives **-89.145 to -25.991 m3/s**, still entirely negative. This is conditional deterministic sensitivity, not a confidence interval or a bound on total uncertainty. Unknown lateral storage, geometry errors and missing fluxes remain outside it.

## Frozen protocol and exact support

[Plan](plan.json) SHA256 `d0879c14fe634adc053ef0d8183610cfbba73890cbee0bbd7ec07853ff735c78` was [frozen](freeze.json) at **2026-12-06 02:30:12 UTC**, before the new joint numerical outcomes and source downloads. Earlier event results and initial public metadata search were known. This reuses five examined April/November windows; it is not independent forecasting validation.

The calculation verifies hashes of both prior result sets, every original interval array and mask hash, seconds of support, station/sign mapping and original signed upper volumes. It subtracts each unchanged storage gain from the measured residual and translates the existing flow-error envelope by the same amount. Reversing flow retains its original absolute-volume exposure. Zero storage and the original p10/median/p90 widths remain separate controls; their quantiles are neither current reach-wide geometry nor physical/statistical bounds. No new width, delay, return fraction or gauge correction was selected.

Every one of the five masks reproduced. All 20 window/storage cases preserve internal Verona cancellation within **7.45e-9 m3**. All 100 upper measurement/geometry scenarios are retained in [results](evidence/run1/results.json).

## Results and retained harms

All entries are signed unresolved mean water-budget residuals in m3/s. The lower and whole-reach columns retain the old median-width results; they do not receive an unmeasured managed-water correction.

| Window | Hours | Upper zero -> median storage | Upper median +/-5% scenario | Lower zero -> median | Whole reach zero -> median |
|---|---:|---:|---:|---:|---:|
| April pre-origin | 68.25 | -22.674 -> -12.379 | -45.422 to +20.663 | -0.803 -> +3.738 | -23.477 -> -8.641 |
| April release | 186 | +21.956 -> +0.866 | -55.235 to +56.966 | +8.602 -> -13.808 | +30.558 -> -12.942 |
| April later storm | 123 | -36.554 -> -44.404 | -108.934 to +20.127 | -20.291 -> -24.637 | -56.844 -> -69.041 |
| November full | 303 | -60.791 -> -53.930 | -85.103 to -22.756 | +2.717 -> +4.811 | -58.074 -> -49.119 |
| November transfer | 246 | -69.544 -> -57.568 | -89.145 to -25.991 | +6.821 -> +11.328 | -62.723 -> -46.240 |

The lower-reach absolute residual worsens in every median-width window, and both April-storm reaches worsen. No control was dropped. November transfer remains negative through the 8% adverse scenario for all four storage cases. At 10%, zero enters the three nonzero-width scenarios but not zero storage. The common adverse fraction needed merely to include zero is 11.012% without storage and 9.115% with median storage (9.264% p10; 8.781% p90). These are diagnostic scales, not measured gauge errors or applied corrections.

## Newly located Natomas evidence

The [operator's SB88 page](https://natomaswater.com/sb-88-compliance/) supplies 2026 hourly-looking CFS records for Riverside, Pritchard and Sankey, plus a stale 2023 Elkhorn file. The provider labels these raw, unreviewed diversion data. [Source audit](source-audit.json), [parser inventory](evidence/operations-inventory.json), raw PDFs and extracted text preserve the evidence.

| Diversion | Parsed 2026 rows | Meters | Last unlabeled local timestamp |
|---|---:|---:|---|
| Riverside | 7,884 | 1 | November 25, 10:00 |
| Pritchard | 7,874 | 3 | November 25, 10:00 |
| Sankey | 7,879 | 5 | November 25, 07:00 |

These observations improve source availability, but they do not yet improve budget closure:

- All end before December 1. Truncating the original masks would change the question.
- No explicit time zone or averaging semantics appears in the inspected text. March 8 skips 02:00 and November 1 repeats 01:00, suggesting civil daylight-saving time; assigning fixed CDEC PST would be unsupported. Extra duplicates and gaps are retained.
- CFS and AC/FT columns alternate by meter. Riverside's totalizer is constant at 1142.46 acre-feet throughout, despite varying CFS. Treating that totalizer as flow or reliable cumulative volume would be wrong.
- These are withdrawals, not observed Cross Canal/Sutter returns. The [Sankey project](https://natomaswater.com/projects/sankey/) describes irrigation intake/canal infrastructure. Exact meter-to-control-volume mapping and river-mile reference still need verification. [RD1000 Plant 2](https://rd1000.specialdistrict.org/plant-2) also uses the name Pritchard Lake and handles both inflows and outflows; a shared name does not make its drainage return the SB88 diversion measurement.

The four fresh SBC/RCO daily CDEC responses are byte-identical to the previous audit: **all 254 rows remain missing**. RD1000 capacities and Sutter Mutual regional-flow links supply no new observed return hydrograph. FSB-contained releases, BSL-contained returns, internal Sutter connections and Natomas Cross Canal/Main Drain distinctions remain explicit; no duplicate water was added.

## Geometry, independence and decision

DWR's historical Sutter high-water service supplied metadata and 135 points with a NAVD88 elevation field. Historical water/levee points do not establish current connected wet-storage hypsometry or a current SB1-SB3 gauge-zero tie. The bathymetry service again timed out. A full Natomas field map was acquired and visually inspected; it labels fields and county boundaries, not surveyed storage curves or gates. No new volume was inferred from it. The large historical SBFCA report was retained as a capped partial response and excluded from datum conclusions.

The frozen candidate October 15-22 independent-event test was **not scored** because no eligible new return/storage package was established. Its dates also occur inside the newly inspected annual Natomas sources; future work must disclose that exposure. There was no substitute event, forecast score or claimed predictive gain.

Decision: retain the conservation ledger and all harms. The concrete next input is verified meter locations/direction, clock/averaging semantics, corrected totalizers and a complete November tail **plus actual drainage return/gate histories**, or connected-storage geometry with current datum ties. No production ingestion/elevation fix is justified by the evidence acquired here.

## Reproduction and evidence

Run on Linux with Python 3 and the existing repository inputs:

```sh
python tools/validation/sacramento_budget_closure/run.py tools/validation NEW_OUTPUT
python python/tests/test_sacramento_budget_closure.py
```

The [initial source snapshot](source.tar.gz) preserves the frozen numerical inputs and executed code. The [4.61 MB source package](source-evidence.tar.gz) contains successful provider bytes, raw manifests and PDF text; unpack it under `evidence/` before replaying `operations_inventory.py evidence`. `inspect_pdfs.py` uses bundled `pypdf` to regenerate text. Source PDF headings and representative first/final pages were also rendered and inspected. [Catalogue](evidence/source-catalogue.json) records hashes and larger/partial originals retained on compute and private local evidence; the full 12.13 MB field map has a compact [inspected preview](evidence/natomas-field-map-overview.png).

Nine focused tests pass locally and on compute. They cover release sign, translated uncertainty, missing/reversing flow, equal-hours/different-mask rejection, holes/overlaps, rate-versus-totalizer separation, duplicate civil labels and incomplete meters. The default local Python lacks pytest, so its attempted invocation failed; the same tests ran successfully as standard-library unittest without installing dependencies.

Compute root: `/srv/fdmr-compute/research/sacramento-budget-20261206u`. All research units used `Slice=fdmr-research-hour.slice`, `EnvironmentFile=/etc/fdmr-research.env`, CPUQuota=100%, MemoryMax=5G, MemorySwapMax=0 and one numerical thread. One-shot units used `TimeoutStartSec`, not ineffective `RuntimeMaxSec`. The numerical result reports 0.025541 CPU seconds and 21,496 KiB process maximum RSS; the launcher reported 46 ms service wall time, 28 ms cgroup CPU and 11.4 MB cgroup peak (different measurement scopes). [Execution journal](evidence/execution-journal.txt) and [receipt](evidence/receipt.json) retain provenance and failures. Production was not changed or deployed.
