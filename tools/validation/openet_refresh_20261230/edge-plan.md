# Can an older overlap recover unequal or two-week delays in satellite coverage?

Registered at 2026-12-30T04:17:37.505549+00:00 before evaluating these alternatives.

Compare the one-day overlap and a one-week overlap. Keep the same six polygons, service contract, stored-measurement protections, request count limit and cutoff. A separate alternative tries day 14 after two consecutive failed ends before going back to the recent cutoff.

Replay the previous five scripted cases unchanged. Add a 13-day moving delay, 13 days of moving empty support and a true 404 outage. Examine the next valid dates through 97 hours, count failures, and check for any rewritten dates.

Select a repair only if complete common-week support and true failure reporting are preserved, the budget is kept and an unsupported test case recovers without a false daily reading. Require the last 31-day coverage of the first candidate to be preserved. Report lagged availability and extra requested date volume as costs.

Only scripted responses can be compared without a configured credential. Existing field records and protected periods remain untouched.

Current inserts and alternative outputs belong to the private guest only. Save the first trial as a unified diff with the results. First candidate SHA-256 receipts follow.

- openet.py 43f50d3116fd46f0f0521b4e6dd84db65cae0b32455c92ef03d10f8e0d309958
- openet_poll.py cca0f9d4bc014d7896e9611e0b52eac787a6e6358452f6b38411271beb9f7b54
- soil.py 981735452f7bc9eec6cb6c0dc33290e29574768d6f66f31ce9dacc329cbbad6f
- fetch.py ffd7406b254ef5d7ad83aa0c5e7b1e3cbd15581ef354a89e7df547a2585c9c1a
- replay.py e24c514076e34ddc0288416d4dffca80a4bd09d4065e8c09b12c65212cac75f7
- candidate.json 27eb5c5e9647734ce655b919ef10f1978e55b06340933f275066c3dd181d024e
