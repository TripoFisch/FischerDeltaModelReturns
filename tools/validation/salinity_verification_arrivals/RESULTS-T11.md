# T11: final predeclared arrivals comparison

All six predeclared scheduled captures, T06 through T11, completed. Forecast origin remains December 6 at 03:00 UTC. The installed timer made the actual requests; no manual observation request, reissued forecast, refit or initialization was made. Predictions, two separately named pre-origin baseline captures, QA and station operators are unchanged. Earlier evidence remains immutable. T12 is outside this round even if the continuing timer later captures it.

## Every scheduled vintage

| Scheduled capture | Actual receipt UTC | Status | Supplemental pairs | Original ANH pairs |
|---|---|---|---:|---:|
| T06 | 06:05 | complete | 63 | 8 |
| T07 | 07:05 | complete | 95 | 11 |
| T08 | 08:05 | complete | 123 | 15 |
| T09 | 09:05 | complete | 172 | 20 |
| T10 | 10:05 | complete | 197 | 23 |
| T11 | 11:05 | complete | 223 | 27 |

The final read-only timer inspection found no retained failed or interrupted attempt in these six scheduled vintages. Exact completion hashes and each status are in `evidence/round-completion-T11.json`; raw flags and revision receipts remain separate for every hour.

## Support and revisions

T11 has 223 supplemental common pairs across all eight stations: 88 western and 135 interior pairs. Accepted target times span 03:15–10:45 UTC. There are 32 elapsed target times (256 station/time opportunities), 33 unavailable elapsed opportunities and 1,236 future target times. The separate original cohort has 27 ANH pairs, ending at 10:30 UTC. Each cohort has one exact mask shared by all six predictors; cohorts are not pooled.

- Against T05, original_store_capture: 6 retained pairs, 0 lost, 0 accepted-value revisions and 21 additions. Additions at prior sites: 2 already elapsed and 19 newly elapsed; at newly represented sites: 0 already elapsed and 0 newly elapsed.
- Against T05, supplemental_preorigin_primary_s6: 39 retained pairs, 0 lost, 0 accepted-value revisions and 184 additions. Additions at prior sites: 17 already elapsed and 147 newly elapsed; at newly represented sites: 8 already elapsed and 12 newly elapsed.
- Against T10, original_store_capture: 23 retained pairs, 0 lost, 0 accepted-value revisions and 4 additions. Additions at prior sites: 2 already elapsed and 2 newly elapsed; at newly represented sites: 0 already elapsed and 0 newly elapsed.
- Against T10, supplemental_preorigin_primary_s6: 197 retained pairs, 0 lost, 0 accepted-value revisions and 26 additions. Additions at prior sites: 16 already elapsed and 10 newly elapsed; at newly represented sites: 0 already elapsed and 0 newly elapsed.

The fixed-support and added-support panels preserve the distinction between observations arriving and forecast improvement. The numerical predictions have not changed. Raw provider revisions/flags, accepted revisions, additions, losses and missing readings are retained rather than silently replaced.

## Errors and all harms

Supplemental MAE, µS/cm:

| Support | Pairs | Free | Initialized | Native | Persistence | 24 h repeat | 25 h mean |
|---|---:|---:|---:|---:|---:|---:|---:|
| all | 223 | 441.50 | 472.37 | 486.14 | 913.71 | 229.75 | 837.34 |
| western | 88 | 760.40 | 803.09 | 873.51 | 1,909.75 | 501.62 | 1,701.65 |
| interior | 135 | 233.63 | 256.79 | 233.63 | 264.44 | 52.53 | 273.94 |
| station:OBI | 31 | 43.83 | 54.95 | 43.83 | 18.61 | 17.97 | 8.61 |
| station:MDM | 25 | 32.51 | 28.04 | 32.51 | 11.84 | 10.68 | 13.66 |
| station:PPT | 20 | 16.16 | 5.76 | 16.16 | 26.60 | 7.55 | 18.36 |
| station:PCT | 28 | 487.07 | 519.52 | 842.56 | 3,241.57 | 921.79 | 3,729.87 |
| station:CSE | 31 | 1,334.86 | 1,422.07 | 1,334.86 | 2,219.13 | 434.19 | 1,374.37 |
| station:EMM | 29 | 410.24 | 415.22 | 410.24 | 293.14 | 168.03 | 93.23 |
| station:ANH | 30 | 803.94 | 931.30 | 803.94 | 867.50 | 170.90 | 887.49 |
| station:JER | 29 | 169.90 | 145.11 | 169.90 | 285.17 | 34.14 | 323.52 |

Separate original stored-baseline cohort, MAE in µS/cm:

| Support | Pairs | Free | Initialized | Native | Persistence | 24 h repeat | 25 h mean |
|---|---:|---:|---:|---:|---:|---:|---:|
| all | 27 | 867.23 | 995.18 | 867.23 | 1,078.48 | 182.52 | 711.07 |
| western | 0 | unavailable | unavailable | unavailable | unavailable | unavailable | unavailable |
| interior | 27 | 867.23 | 995.18 | 867.23 | 1,078.48 | 182.52 | 711.07 |
| station:OBI | 0 | unavailable | unavailable | unavailable | unavailable | unavailable | unavailable |
| station:MDM | 0 | unavailable | unavailable | unavailable | unavailable | unavailable | unavailable |
| station:PPT | 0 | unavailable | unavailable | unavailable | unavailable | unavailable | unavailable |
| station:PCT | 0 | unavailable | unavailable | unavailable | unavailable | unavailable | unavailable |
| station:CSE | 0 | unavailable | unavailable | unavailable | unavailable | unavailable | unavailable |
| station:EMM | 0 | unavailable | unavailable | unavailable | unavailable | unavailable | unavailable |
| station:ANH | 27 | 867.23 | 995.18 | 867.23 | 1,078.48 | 182.52 | 711.07 |
| station:JER | 0 | unavailable | unavailable | unavailable | unavailable | unavailable | unavailable |

- all, 223 pairs: previous_24h_repeat, free, once_initialized, native_cadence, preceding_25h_mean, persistence (increasing MAE).
- western, 88 pairs: previous_24h_repeat, free, once_initialized, native_cadence, preceding_25h_mean, persistence (increasing MAE).
- interior, 135 pairs: previous_24h_repeat, free, native_cadence, once_initialized, persistence, preceding_25h_mean (increasing MAE).

Relative to free, the supplemental MAE difference is +30.87 µS/cm for initialization and +44.64 µS/cm for native cadence. Positive differences are harms. All 198 station/group/lead panels per cohort and all 108 original / 339 supplemental overlapping positive-MAE harms remain in the score files. These panel counts are not independent events. Only the predefined day 1 and days 1–3 lead groups have observations; later days remain unavailable. No daily mean is eligible, and no prospective storm rule was frozen, so storm skill is unclassified. This correlated early prefix does not establish significance or general forecast skill.

Native and free are distinct frozen arrays. They differ in 30 of the 223 scored supplemental cells, with maximum absolute difference 2,266.66 µS/cm. They differ in 2 original-cohort cells. Full arrays still differ in 9,250 of 10,144 cells. Exact array hashes and masks accompany the figure.

## Frozen horizon and continued collection

The forecast still ends December 19 at 08:00 UTC: 317 hours after origin, 19 hours short of the requested 14 days. The retained historical carrier-clock witness identifies the archived Delta publication end measured from PST midnight; it does not establish a hard agency forcing limit. Issue #267 tracks future origin-relative coverage and source-validity work. No frozen forcing, target or prediction was extended.

At 2026-12-06T11:05:39.585691+00:00, the systemwide timer on `bay-model` was enabled, active and persistent; the latest service result was successful. Its pinned verification source and every frozen input hash matched. It runs independently of the laptop/chat with one CPU, 2 GiB memory, zero swap, one numerical thread and a three-minute timeout. It retains raw/QA/revision/score receipts in `/srv/fdmr-compute/research/salinity-live-verification-20261206w-v2/captures`. The finite hourly calendar ends December 21 at 07:05 UTC; code refuses provider requests at 08:00 UTC. Collection depends on the remote host, storage and provider remaining available. Persistent startup catches one actual request rather than fabricating missed hourly vintages. This does not automatically update the public notebook.

The historical 08:50 readiness receipt remains unchanged. The new final inspection is `evidence/timer-readiness/inspection-final-T11.json`. Useful read-only commands are `ssh bay-model systemctl status fdmr-salinity-verification.timer` and `ssh bay-model journalctl -u fdmr-salinity-verification.service -n 30 --no-pager`.

## Execution and reproduction

Two initial audit attempts failed on strict-positive harm membership at floating-point ties. Their exact source, freeze, streams and journals are preserved. The separate final auditors keep every original producer harm row and unchanged metric tolerances, record independent sign disagreements, and check exact membership against independently checked published MAEs. Nine original-cohort rows are +2.2737367544323206e-13 µS/cm in published arithmetic and zero in independent summation; they are retained numerical ties, not material forecast harms. See `AUDITOR-V2.md`. No capture failed and no scores or thresholds changed.

The local freeze clock reads 11:12:24.002 UTC and the same-host launcher starts at 11:12:27.163 UTC, after hashing that frozen archive. The compute audit clock separately reads 11:12:20.987–11:12:21.167 UTC. These host clocks are not synchronized; causal freeze-before-launch ordering is established by the retained command sequence and same-host receipt, not by comparing their UTC timestamps. Source archive SHA256: `e93f6aecad8d46e7ddfb0188feff219266f8b032dd0ae4a7209759eafd3089ef`. Freeze SHA256: `dfa1d93423c5a793ff18c9a8c35163505c48b89ddf9f55759ada1c4ca2b17ba5`. The actual observation receipt, snapshot clock, local launcher clock and compute clock are retained separately.

T11 full-capture plus fixed-T05 and previous-T10 comparison audits pass 43,111 scalar checks. Across all six scheduled captures, 6 full-capture audits and 11 pair audits pass 245,831 checks, maximum discrepancy 2.91e-11. The audit is bounded to one CPU, 2 GiB, zero swap and one numerical thread; exact runtime and service journal are retained in `evidence/t11-compute/`.

Run `python tools/validation/salinity_verification_arrivals/reproduce_final.py` for read-only offline replay. The complete notebook reconstruction bundle includes frozen prerequisites, independent audits, raw receipts and every earlier vintage. No future observation or new physical forecast is created by replay.
