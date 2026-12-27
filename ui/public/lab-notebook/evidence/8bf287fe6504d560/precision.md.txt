# Can the published file keep salinity within the original tolerance?

Registered 27 December 2026 UTC on the 2ed46c9b working tree after
[the first replay](replay.json) failed two of three file checks.
Humboldt and Bosporus had maximum errors of 0.00019731 and 0.00013254.
The hydraulic and transport checks passed. Keep that failure visible.
The [file codec](../../../crates/fdmr-format/src/lib.rs) maps a day's
finite range to 65,534 equal intervals when requested. Around 25 units of
range, half a step is already 0.00019. The stratification check decodes
and encodes the same files again to add its field.

## Comparison

Keep the [same paired replay](replay.md) and exact frozen driver digest,
fe3ff6306aaf33d88a787aa21201f38a6b6c875b5f36a887be12af5efd6d68ab.
Keep the same 192 comparison times and all earlier checks. Change only
storage of salinity in the three corrected networks. Opt in to the
file format's existing 32-bit float through both writes. Maintain the
default compact encoding everywhere else and for all other fields.
Compare with the stored result for compact files. Do not resample
observations, select times or adjust any model parameter.

Require all three to meet the same 0.0001 absolute readback criterion,
the diagnostic field to survive, both clocks and depths to match, and
control hydraulics, channel and pool results to be reproduced. Include
the gate element in the readback check. Verify that the total daily file
size increase is exactly two bytes per stored salinity value with no
format change. If any test fails, hold publication and report it.
Retain only as an engineering correction if it passes, subject to the
regression suite. Storage accuracy places no bound on real-world error.
