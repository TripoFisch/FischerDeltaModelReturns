# Regional release verification

Commit `48d8caff4752a5bdccb03a6e1ed72ba873e3e92b` was merged into main
before the official runner, notebook and basemap deployment. The public viewer,
fresh Rhine and Columbia data, display masks and expanded basemaps passed the
retained bounded HTTP checks on 6 December 2026. These checks establish delivery
and data consistency; they do not score currents, forecasts or browser speed.

The full check passed **114 checks from 50 GETs**, retaining 6,502,224 response
bytes. The Rhine sea has 2,013 nodes and 3,748 triangles. Three unsupported
tidal-to-sea mouths remain explicitly marked as degraded, with no invented
cuts or particle transfers. The Columbia Cowlitz marker describes a measured
boundary input; it does not invent an upstream modeled channel. Eighteen
first/current/last-day flow and quality headers agree with their geometries,
units and time axes. Nine PMTiles ranges agree with the staged archives. Their
whole-file hashes belong to the separate official activation receipts.

The first phase-one verifier incorrectly expected the map revision token in
the entry JavaScript rather than its verified direct import. The first full
verifier incorrectly required quality-field descriptor order to match the
index; the format identifies fields by name. Both failed attempts and their
executed sources remain in the package. The corrected check requires exact,
unique names, units, dimensions, lengths and clocks.

The Rhine nightly run published its corrected live data, then failed its
river-only hindcast because a tidal display mask named reaches absent from
that replay. The failure report is retained. [PR 266](https://github.com/TripoFisch/FischerDeltaModelReturns/pull/266)
allows an inapplicable mask to be omitted only in that hindcast case; malformed
assets, live missing targets and partially represented masks still fail.
The fix passed four CI jobs and independent review and was merged as
`fe62868150ea8806c075d161aab9e930644653b3`. This captured release does not claim
that the later fix had already been deployed or that the failed hindcast passed.

The official deployment also passed 195 public notebook/site checks, including
183 exact hashes. The previous release was retained with 15,170 verified
entries and 5,308,655,220 verified file bytes; its original rollback path remains
usable. Those receipts are separate from the 114 regional checks.

## Offline replay

From a checkout, run:

```text
python tools/validation/regional_release_verification/reproduce.py
```

From notebook downloads, put `reproduce.py` and `manifest.json` in one folder
and all 16 manifest-listed downloads under its `evidence/` folder using their
listed names. Python 3.12 or later is sufficient; no third-party package,
checkout, native solver, remote server or network is required. The replay checks
all evidence hashes and captured responses, then recomputes all 114 checks and
both regional summaries from the exact executed verifier. Earlier failed
attempts remain hash-checked rather than silently discarded.

The old live verifier is retained as executed source. Its live entry point
expects the original workspace and deployment context; use the offline replay
above for this historical record. Current release checks must use a freshly
confirmed main commit and installed model fingerprints. Those fingerprints are
not Git commit identifiers. No browser rendering or frame-rate test was available.
