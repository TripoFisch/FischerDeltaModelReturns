# Gate, Sacramento and navigation follow-up — 6 December 2026 UTC

This round changes navigation and adds reproducible observation comparisons.
It does not change production current corrections, river parameters, particle
stepping or salinity initialization.

## Science results

- Gate: all 32 February 2017 transects use actual hourly native fields. Vector
  RMSE is 0.573 m/s for native currents, 0.531 for the fixed depth-uniform control
  and 0.920 for zero current on identical support. The uniform control has local
  harms and changes the mean over the observed subset as well as vertical shape.
  Separate profile decomposition supports investigating shape and direction.
  Fixed half-hour shifts worsen aggregate error; 25 m position probes have small
  aggregate effects. No correction is promoted.
- Sacramento: current Knights Landing gate records improve the operations
  inventory, but do not provide a complete qualified discharge boundary.
  Native integration and clock diagnostics do not close the old-geometry
  November deficit. All five masks, lower-reach harms and failed cases remain.
- Salinity: the first elapsed capture supplies only seven common pairs with
  supplemental baselines. Initialization is mixed; the prior 25-hour mean wins
  overall. Future verification preserves raw observation revisions, all harms
  and the unchanged forecasts. Code/QA identity cannot change within a capture
  root, even after an interrupted attempt or across UTC hours.

Complete methods, measured supports, results and decisions are the three new
lab notebook records. The first-capture evidence remains immutable; installation
and later observation vintages are separate operational records.

## Software and verification

The editor's navigation now sits outside the map and controls panes. Results and
help pages explicitly name their return-to-map link, and deployment region
inference also handles explicit `index.html` URLs and empty query parameters.
The website separately replaces the requested introduction, preserves Gavin's
latest note, moves regime-specific Status into a compact left box, and switches
architecture diagrams in place with keyboard and history support.

Local checks: 35 focused Python tests; 32 viewer unit tests; Svelte check with
zero errors/warnings and a successful production build. The Gate public replay
verifies 55 manifest files, all 32 paired blocks, every result field and 157,634
independent scalar/witness checks. Sacramento's independent audit passes 684
checks; the salinity raw-row audit passes 31,815. Separate Gate profile review
passes 113,276 checks, with its source and receipt retained in the package.

Website build, six layout/navigation tests and five main-only deployment-guard
tests pass. Website PR5 was merged and deployed by the repository's official
script; HTTP checks verify all seven affected routes and the requested content.
Live visual interaction could not be checked: Windows browser URL-policy
enforcement stopped computer use. No alternate browser automation was used.

The finite salinity installer reuses the existing main-source guard, checks
the shared 8-CPU/22-GiB/zero-swap limits and gives its service one CPU and 2 GiB.
It refuses existing experiment paths/units, pins read-only source, and requires
the first capture to succeed before enabling the calendar. The timer ends on
21 December; code also refuses network work from 08:00 UTC that day. It does not
modify forecast production. Repository CI and main-only release checks remain
required before deploying the model changes.
