# Independent upper-river timing search

No eligible independent Wilkins→Verona pulse was found in the frozen source
intervals. **No new upper model prediction was scored and upper travel time
remains unvalidated.** This search followed the six-window lower-river comparison;
its [separate plan](upper_plan.json) was frozen before new dates or scores were
selected. It does not change the completed [lower-river findings](RESULTS.md).

The selector uses only Wilkins discharge values to identify a complete 14-day
pulse. FSB (Feather), Bear and Verona contribute finite-support masks, never their
amplitudes. It requires complete native 15-minute support at all four stations
from seven days before origin through two days after the score window. It uses
the original closed-pulse prominence, interior-peak and half-excess recession
criteria. Any score-window overlap with the six already scored windows, April or
November is excluded. No fallback control or post-result relaxation is allowed.

| Cohort | Daily origins examined | Excluded for score overlap | Remaining | Remaining closed-pulse origins | Fully supported remaining windows | Selected |
| --- | ---: | ---: | ---: | ---: | ---: | --- |
| Jan 1–Mar 15, 2026 | 74 | 52 | 22 | 0 | 0 | None |
| May 15–Oct 15, 2026 | 154 | 68 | 86 | 8 | 0 | None |

All 22 nonoverlapping winter windows have at least one missing or rejected FSB
knot; Wilkins has a gap in three of them. Bear and Verona are complete over those
support intervals. Even the best minimum station coverage is 99.819%, and that
window has no eligible pulse. Thus winter is limited by both excitation and
continuous source support after the already tested events are excluded.

All 86 nonoverlapping warm-season windows have at least one missing or rejected
Verona knot, 83 have an FSB gap and nine have a Wilkins gap. Bear is complete. The
eight pulse origins below describe overlapping windows in **two clusters**, not
eight independent events. Coverage includes the seven-day history and two-day
filter padding as declared.

| Origin | Wilkins pulse excess, m³/s | Wilkins coverage | FSB coverage | Bear coverage | Verona coverage |
| --- | ---: | ---: | ---: | ---: | ---: |
| May 29 | 54.26 | 99.864% | 98.551% | 100% | 76.585% |
| May 30 | 45.33 | 99.864% | 98.551% | 100% | 76.585% |
| May 31 | 35.94 | 99.864% | 98.551% | 100% | 76.585% |
| Jun 17 | 21.30 | 100% | 97.826% | 100% | 99.955% |
| Jun 18 | 24.45 | 100% | 97.645% | 100% | 99.909% |
| Jun 19 | 27.32 | 100% | 97.645% | 100% | 99.728% |
| Jun 20 | 27.02 | 100% | 97.645% | 100% | 99.728% |
| Jun 21 | 23.11 | 100% | 97.645% | 100% | 99.728% |

The declared continuous requirement is deliberately strict: even a short missing
forcing interval can trigger the existing coupled-storage restart and warmup,
and a filtered crest requires continuous surrounding support. These data are
still useful for other carefully declared diagnostics; this result does not say
that their entire records are bad or that no wave propagated. It says the
requested independent continuous upper-event test cannot be supported from these
retained intervals under its preregistered rules. No model error can be inferred
from an event that was not scored.

The next useful step is to obtain independently quality-controlled continuous
boundary records or a new, independently selected event. Any future use of
estimated observations, alternative gauges or uncertainty-aware gap treatment
must be a separately declared comparison with source provenance and uncertainty;
it must not retroactively turn these rejected candidates into passes. Adding a
measured boundary still requires the correct control volume and travel/storage
relationship rather than treating an upstream drain observation as immediate
Sacramento inflow.

The [compact receipt](upper_selection_summary.json) retains all 228 candidates,
every exclusion and station coverage, source quality and source/code hashes. The
original selection is archived at
`/srv/fdmr-compute/research/river-salinity-20261204b/upper-selection.json` and locally
at workspace-relative `outputs/river-salinity-increment/upper-selection.json`.

- Frozen plan SHA256: `77fc62a7b1e3e7020037956d112dd0fb636918af4dafe6b6a0b75661a6372596`.
- Original selection SHA256: `01561a307c43f739133bd70eafd159dcf52881c57d27658b9bd4f4754e7fc03d`.
- Selector and original source-plan hashes were reverified after selection.

The two focused regression tests check invariance to downstream/tributary
amplitudes, rejection of a single missing pre-origin tributary knot, exclusion of
already scored dates and correct endpoint-touching behavior.
