# JSON key types stopped the first budget run

The first [budget import](budget.py) stopped before any component scores. The yearly accounting function keys its years by integer in memory, whereas JSON always stores those keys as strings. A direct comparison of the two dictionaries therefore fails. The original check at the beginning of budget.series is preserved with all [first attempts](supply.sha256).

In a separate runner use a wrapper around the same dayflow reader. The wrapper serializes and deserializes **only** the returned metadata under strict finite JSON. Compare that exact roundtrip structure against the unmodified yearly preflight record. Keep all dates, weather years, flow values, signed terms, clocks, methods, acceptance thresholds and paired support in the original scripts. Report the normalized setup with its own hash. No access to additional measurements.
