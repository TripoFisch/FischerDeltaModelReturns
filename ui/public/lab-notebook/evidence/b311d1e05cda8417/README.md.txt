# A pressure-free test on the same Martinez reading

This is a prospective supplement to [the separate pressure
trial](../delta_native_pressure_issue_20261231/README.md).
It awaits the first valid station receipt from 31 December 2026,
12 UTC. An issue after the cutoff has a shorter real forecast lead.
The first admissible target is 15 UTC. No outcome is available yet.

The supplement uses the single earlier lookback already recorded by
the pressure trial, including event-stage agreement, the exact cutoff
and a forecast of astronomical tides from Amorco Pier. Neither the
original tide nor any alternative includes a pressure adjustment.
The control, signed level, six-hour changes and stable half-window
calculations follow the [locked network
study](../delta_tide_network_20261231/README.md). A pre-existing
nonzero shift or a missing astronomical neighbor can leave every
forecast identical. Such a receipt would carry no exposure to the
proposed timing change.

Run [clock_supplement.py](clock_supplement.py) with its own working
directory, the primary pressure trial's work directory and the
SHA256 digest of the primary issue receipt. This must occur after
the first accepted issue and before 13 UTC. If the primary issue
cannot be released, keep this test unavailable. The program makes
no network requests.

Wait for 14 January 2027 at noon UTC and for the pressure trial's
independent target receipts. Use the same two directories and
the supplement's original timing digest followed by `--verify`.
This second digest belongs to the timing forecast. The verifier
checks the pressure link and reads the same two CDEC event files.
Only observations at or after the first target qualify. Each
period needs coverage of at least 80 percent of its hours.
The record remains a one-start research test.
