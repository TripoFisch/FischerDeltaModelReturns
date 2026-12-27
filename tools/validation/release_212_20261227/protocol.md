# Can the complete two-repository release ship as Sturgeon 2.1.2?

Registered December 27, 2026 UTC. Baseline model `d72d97831c027a286f9c8e47f032a264ab7fcd7c`,
website `8cd6c2659eb5f5b7b21a18905dae0998d57e729a`.
The last model and site tags are `v2.1.1` and `sturgeon-v2.1.1`.
The installed code is `c0992092dba56e9cf40cfc0ba4414fa82eaa43da`.
Compare the complete candidate with those versions before promotion.
Test one patch with no new scientific decisions. Preserve the
[previous rollout](../observations_release_20261227/README.md),
source evidence, original forecasts, data and deployed files during the switch.

Require the same version across Rust, Python, the browser, the two
release pages and the new regional scorecard file. Keep the old score
files available unchanged. No changes to measured values, shared
forecast times, historical references or held observations. Require
all 410 recorded entries and their evidence to survive exactly, plus
the release record. Check local documentation, reference indexes,
notebook generation, tests and website build. Keep all nine regions,
the 14-day errors and six fish examples. No new outcomes, scoring,
future observations, or recalibration. An unavailable forecast
comparison remains N/A.

The source checks decide whether to submit this candidate for packaging.
Do not activate until main and the candidate are identical, the
release build and tests pass, staging verifies its source and installed
versions, the previous rollback is available and disk space is adequate.
Use the Linux wheels from the matching build, a checked viewer,
portable sources and SHA-256 checksums. Preserve provider files, data,
previous tags and website metadata. Test the live model in Chrome
and Edge for all regions and verify public downloads and both tags.
If an installation check fails, stop the switch or restore the prior
version and record the problem.

The owner amended runner retention on December 27 before activation.
Hold the old deployment only through the switch and live checks.
After successful publication remove redundant runner code, environment
and viewer installations, release backups and spent staging archives.
Inventory and validate resolved paths first. Exclude active dependencies,
the forecast and observation stores, protected experiments, basemaps,
configuration and credentials, and the GitHub archives. Check the
released files, installation, scheduled jobs and free space again. Use the release assets for the final
commit-specific receipts so publishing them cannot change the tag.
A passing deployment establishes delivery only.
