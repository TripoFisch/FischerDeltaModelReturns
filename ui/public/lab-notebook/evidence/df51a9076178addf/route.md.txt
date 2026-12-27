# Does the unnamed forecast reach belong to the Willamette?

27 December 2026 UTC, `da5cd9c48fcc55d40393c8d88c4f4413dddd9913`. The
[upstream check](protocol.md) found that NOAA supplies an exact
USGS ID and a named station for Salem, but no river name in the
reach forecast. Resolve that ambiguity before using the link.
The registered reach 23791093 is about 0.4 km from the gauge.
NOAA lists two incoming reaches of order seven and one outgoing
of order seven. Do not use proximity alone to substitute a reach.

Follow the published NWPS reach links in both directions. Check
that each first neighbour links back to this reach. Require a
named Willamette River on at least one upstream branch and the
downstream route, with no conflicting main river name on either
route. Stop each path at the first named reach, a broken link,
or after five steps. Stay on order seven or higher, document
branches and omissions, and require the same reach ID in every
link. Do not use measured flows or evaluate a correction.
A success supports the identity test only. If unresolved, no
two-source historical test.
