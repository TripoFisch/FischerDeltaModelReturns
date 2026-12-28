# Can the North Sea feed stay current between nightly cycles?

Registered December 27, 2026 UTC before this local test. Control is Sturgeon 2.1.2 at `511623e1969e0cfd3aa880995c5d1310c82f4379`.

Why can the hourly Rhine forecast reference an old sea field despite a successful nightly fetch?

Compare the configured nightly and hourly paths, cache and stale thresholds. Exercise ordinary and failed updates with a controlled provider clock.

Age in hours, requested windows, publication times, retries and preservation of prior valid coverage.

Use the documented 16-hour warning and release refresh as the baseline. Test a bounded refresh before the existing 13-hour alert. Require real provider times, no repeated full downloads on every hourly cycle, no partial replacement and no false freshness during an outage. No network access or scheduling changes on a live runner.

No online edits, no change to issued predictions, no opening protected forward tests. Use existing published evidence and local copies only. Record failures and limits. Stop on a mismatch in source, units, timestamps or coverage. No production promotion from a diagnostic or a synthetic check.
