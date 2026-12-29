# What reaches Holland Cut through junction 102?

[Source experiment](holland-inflow-sources-plan.md) · [Storage experiment](holland-storage-return-plan.md) · [Source ledger](sources.json) · [Opening ledger](storage.json) · [Upstream gauge check](gradient.md)

**Franks Tract supplies about 22–24% of the gross flow entering channel 117 from junction 102 in these four model replays.** Its water was consistently saltier on the way out of the tract than on the way back at this opening. It exported a net amount of tracer in September and October and took in a net amount on the two November starts. Counting only its inflow to Holland Cut would miss both reversals.

## What the surrounding channels contribute

Positive excess is conductivity above the Holland gauge mean, multiplied by volume. The following rates are in (µS/cm)·m³/s. The first two columns include both directions. The donor columns count only water the mixed junction sent into 117. More than one channel can carry the same water during a tidal cycle.

| Start | Net into 117 at 102 | Net into 117 at 99 | From 121 | From 264 | From 120 | Other input at 102 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Sep 3 | +5,048 | −4,522 | −473 | +2,686 | +37 | +3,715 |
| Oct 3 | +13,705 | −13,307 | +11,182 | +9,463 | +325 | +12,235 |
| Nov 2 | +2,226 | −2,247 | +8,950 | +5,537 | +227 | +7,210 |
| Nov 19 | +7,034 | −7,357 | +11,802 | +8,216 | +251 | +8,412 |

The 25-hour comparison used 1,338, 1,337, 1,338 and 1,218 Holland readings. These are the Holland observations available without requiring a matching Bacon observation. The first study reserved the final column for all inputs outside the modeled channels. It led in September and October. Channel 121 led in November. No single named donor met the three-start rule here. Junction 99 exported excess on every grouping even though 115 supplied substantial gross return flow. On the separate route at 98, channel 116 led the excess entering 114 consistently on the October and November starts. September had a net export there.

## Resolving the other input

We instrumented the only modeled opening between 102 and the Franks Tract storage pool. At each substep we measured water and conductivity in both directions using the pre-update pool concentration and the junction mixture. For water leaving the pool, we applied the same fraction entering 117 as the transport solver. We checked other external inflow and verified that node 102 had no bank or level-boundary exchange.

| Start | From tract | To tract | Net out | From tract into 117 | Share of entry at 102 | EC out / back | Net tracer out |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Sep 3 | 64.44 | 58.34 | +6.10 | 53.91 | 23.70% | 391 / 324 | +6,311 |
| Oct 3 | 60.00 | 65.79 | −5.79 | 49.24 | 23.22% | 871 / 727 | +4,416 |
| Nov 2 | 54.66 | 72.21 | −17.56 | 44.07 | 23.08% | 637 / 562 | −5,818 |
| Nov 19 | 58.57 | 66.93 | −8.37 | 47.90 | 22.23% | 586 / 519 | −405 |

The flow columns are m³/s, EC is volume-weighted conductivity in µS/cm and the last column counts raw conductivity transport at the opening in (µS/cm)·m³/s. October demonstrates why flow direction is insufficient. Water moved into storage on balance, yet a smaller amount of more conductive water exported more tracer than the returning water carried back. These are flows through **one of seven modeled openings**. Other openings and the changing pool inventory matter to a whole-tract budget.

The storage term accounted for the full remainder across 16,080 five-minute steps. The largest absolute differences were below 1.2 × 10⁻¹⁰ m³ and 6 × 10⁻⁸ (µS/cm)·m³. All eleven station series matched exactly. These figures describe the solver. Direct measurements at the seven openings would be needed to judge whether complete mixing in the tract is physically adequate.

**Decision.** Preserve the model and archive. Test a spatially resolved representation of Franks Tract with station and flow checks at its openings. Keep the 116 to 114 pathway in the comparison. The direction changes rule out a uniform subtraction of salinity here.

## Reproduction

Use the [same scratch setup](gradient.md). From this directory run `python sources.py --check` and `python storage.py --check` for the compact archives, then `python -m pytest -q`. To regenerate, start from the four verified case caches created during the gradient experiment. Complete the four `sources.py --capture CASE` runs, run `sources.py` once to assemble the receipt, and repeat those steps for `storage.py`. Use a separate study copy. The transport wrapper observes each solver substep and checks the stored ledger at five-minute resolution.

