# A November discharge forecast along the upper Sacramento

At Colusa and Wilkins Slough the archived California Nevada River Forecast Center forecast (CNRFC) tracked the falling river better than holding the last reading. At Bend Bridge the hold won. This checkout retains only 15 future hours of the November 24, 2026 18 UTC issue. It cannot establish how far the full provider forecast extended.

## What overlaps

RMS errors in m³/s against each station's 15 USGS measurements on the hour, from November 24 at 19 UTC through November 25 at 09 UTC. The joined series is the station input constructed by Sturgeon's one-day handoff. It uses the historical gauge reading at issue and fades its initial difference with the provider linearly over one day. This measures the input at the gauge. A routed forecast farther downstream would require a separate test.

| Gauge | CNRFC | Joined input | Last reading | Change in volume from joining over 15 h |
| --- | ---: | ---: | ---: | ---: |
| Bend Bridge | 1.986 | 1.985 | 0.637 | +63 m³ |
| Colusa | 1.128 | 1.080 | 5.838 | −4,268 m³ |
| Wilkins Slough | 0.481 | 0.537 | 4.982 | −4,216 m³ |

The volume calculation uses the full 15 one-hour intervals, including the value at issue. This is the difference between two prescribed inputs. The sequence is too short for the planned crest study or a complete daily water balance. Most highest values occur at the window's edge. The USGS database copy has no measurement with a fetch timestamp before or at issue in the prior week. While an observation was stamped exactly at issue at each site, the recorded fetches were about ten hours later. The comparison shows what the handoff would have done using today's copy of the measurements. It cannot prove that these observations were available then.

## After the file ends

Once the stored record ends, the code keeps its last adjusted value. The table compares that fallback with holding the original issue reading through December 3 at 08 UTC. Both are reconstructed inputs. CNRFC is absent from these 191 later hourly comparisons per site.

| Gauge | Last adjusted flow | Original reading | RMS with adjusted flow | RMS with original reading | Mean signed error with adjusted flow |
| --- | ---: | ---: | ---: | ---: | ---: |
| Bend Bridge | 158.30 | 158.86 | 10.24 | 9.95 | −5.47 |
| Colusa | 159.43 | 167.35 | 16.90 | 22.88 | +11.05 |
| Wilkins Slough | 170.67 | 179.25 | 22.73 | 30.54 | +19.95 |

All values are in m³/s. On day seven the constant inputs missed the rise at Bend Bridge by 23 m³/s on average while remaining too high at Wilkins Slough by 32 m³/s. By day eight Colusa had changed from an overestimate to an underestimate. The remaining 14 hours of day nine are partial. Continuing a fall indefinitely would miss the next pulse.

## Evidence

Local Sturgeon 2.1.2, revision `511623e1969e0cfd3aa880995c5d1310c82f4379` and the existing watershed repairs. Use Python 3.11 or later with the project dependencies and `python` directory on the module path. Run `python -B verify.py` here to recompute the original paired hours, the crest coverage check, the receipt audit and the tail sensitivity. Inputs are `sacriver.json` and the repository fixture `python/tests/fixtures/cnrfc_2026112418_UpperSacramento.zip`. The comparison script records their SHA-256 digests alongside the relevant code. Only QINE discharge is used. The normal adapter and handoff are checked against a direct calculation at each paired time, including a test that later readings cannot affect the start.

On the dedicated offline guest, from an empty folder use `python /path/to/extract.py /path/to/nov19-frozen/gauges.sqlite` to repeat the extraction. See the [earlier salt and flow report](../bay_antioch_20261227/README.md) for the frozen package receipt. All 53 files verified before and after. The extraction took 3 seconds and peaked at 11,472,896 bytes. The three reports reproduced locally and on the guest. No live data, published scores or settings changed.
