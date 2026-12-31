# Can San Pablo Bay’s deep channel and shoals carry the tide east?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/san-pablo-native-20261231.html) · Bay and coastal interfaces · 2026-12-31 · completed

The survey improved part of the tide. Forcing the far end with a second forecast recovered more of the signal, yet required thousands of cubic metres per second of artificial exchange. Six private alternatives are now on file for later checks.

## Question

Can Sturgeon compute tidal motion through the northern Bay with mapped cross sections and fewer errors than the external water-level forecast?

## Method

Run Sturgeon’s Saint-Venant equations from the Golden Gate through Central Bay, San Pablo Bay and Carquinez Strait toward Chipps Island. At the western end use 96 past hours of San Francisco water level followed by a tide forecast. At the eastern ends hold preceding Freeport and Vernalis flows. No later observations drive these calculations.

Use mapped lengths with separate shallow branches, alternative half-length storage arms and a finer clock. Then separate San Pablo and Suisun effects and replace the 27.204 km mean San Pablo section with seven contiguous surveyed sectors.

Extend the eastern reaches in three steps following the C28 main stems, interties and terminal stores. Repeat with the branches joined and separated. Then issue a private fourteen-day forecast with measurements and collection times frozen before launch.

Use the measured span on each side of seven San Pablo cross sections to give the flats their own transverse momentum, then test a deeper divide and combined through-flow and storage. Compare stage and currents at the original sites and half the time step.

Let outgoing waves feed finite storage on the inland side of the two trunk channels. Use the channel’s measured area and width to set wave response. Test a common receiver and the dimensions of the smaller connecting waterways.

Impose one forecast level at a time. Score only the unforced neighbor, and measure how much extra water the imposed boundary needs to reconcile the two sides.

## Measured

Score centered water-level error at Martinez and Port Chicago on common hours. The December 2024 panel includes real NOAA San Francisco Bay Operational Forecast System (SFBOFS) forecasts. Compare both current components at the two meters, preserving the sensor-depth checks separately.

## Results

Across the first 48 hours, the average section missed Martinez by 10.16 cm and the deep and shallow branches missed by 8.92 cm. SFBOFS missed by 7.34 cm over the same 480 hours. At Port Chicago, the respective misses were 11.57, 13.80 and 8.03 cm across 432 hours. Removing the hours before NOAA archive posting did not change the ranking.

The San Pablo split alone gave the same trade-off across twelve 2023 launches, three earlier 2024 launches and ten December launches. Ten other starts lacked the required earlier tide history. At Southampton Shoal, the seven-sector unsplit route missed the direction and magnitude of the current by 19.4 and 15.8 cm/s at two depths in December. Published tidal current predictions missed by 15.6 and 15.1 cm/s.

The full inland extension and divided San Pablo section raised December 48-hour error to 14.47 cm at Martinez and 21.49 cm at Port Chicago. Extending only the main stems with a single section gave 8.42 and 12.79 cm. None beat both original controls.

The 03:00 UTC private launch of 31 December produced six native alternatives. Both mean-section 1.6 m branches ran dry during initialization. Gradual startup and the 4 m split independently restored a wet solution. The two production comparison nodes are 294 and 302 m from the gauges with 42 native hours left. A forecast is not evidence of skill.

The transverse storage calculation conserved section volume to within 3 × 10⁻¹⁶ at equal elevation in all seven survey sectors. In December it reduced the longitudinal split’s 48-hour Port Chicago error from 14.12 to 13.97 cm. That 0.15 cm gain is smaller than the 0.36 cm change in the two-gauge time series on halving the step. The simpler section was closer at 11.57 cm.

Allocating a deeper, 4 m partition to transverse storage brought the Martinez vector error from 36.73 to 33.59 cm/s in December. The published current predictions missed by 15.74 cm/s. Both inland stages worsened. No change was selected.

Two independent receiving areas brought December Martinez error from 10.16 to 9.16 cm, yet raised Port Chicago error from 11.57 to 14.49 cm. Sharing a receiving area, sizing the openings by inland channels or adding the transverse geometry did not overcome that tradeoff.

Predicting Port Chicago from a constrained Martinez lowered December 48-hour centered error from 11.58 to 9.51 cm against NOAA at 8.03 cm. Reversing the experiment with a measured transverse route gave Martinez 8.56 cm against NOAA at 7.34 cm. The latter also lowered Martinez current error to 23.84 cm/s. The implied internal source in that run averaged about 4,360 m³/s in root mean square magnitude across the launches. It does not close the water budget.

## Physics

The network conserved flux at ordinary junctions. An imposed interior level introduced an additional source large enough to preclude combining those solutions. Two simpler splits also failed a wet-depth check in the prospective warm-up.

## Prediction

NOAA was closer at both level gauges. A transverse model with a predicted inland height improved the Martinez current, which still lagged the published tide-current estimate.

## Decision

Keep the production Bay field. Reject the artificial interior source and retain the separate numerical forecast receipt for future checking.

## Limitations

Removing the average height from each matched series resolves the different vertical references only for comparing tide shape. These historical exercises cannot score flood elevation or establish prospective accuracy. Launch dates overlap. The surveys partly postdate the replay.

The model represents section means. A meter samples a local current. Depth correspondence is unverified at the Martinez instrument. Freeport and Vernalis are only proxies for the total freshwater supply.

Inland reaches in the extension use effective geometry and omit water withdrawals. The forward issue uses only observations fetched by the nominal start. Timing comparisons begin after the separate save receipt.

The internal boundary comparison uses a different measured location to supply each launch. The current and stage instruments at Martinez are co-located. The prospective issue has not matured and remains outside all published scores.

## Reproduction

With the installed Sturgeon Python and native library, run pilot.py with the neighboring bay_strait_20261229 study directory and a fresh output directory. Run sweep.py with that study directory and a fresh JSON output path. These programs use the pinned survey, archived hourly extracts and earlier gauge forecasts.

Run east.py and transverse.py with the same study directory and separate new JSON paths. For a prospective launch use fresh.py with that study directory, the observation database, a new JSON path and --published pointing at the Sturgeon cycle. Verify a saved packet with verify_forward.py and its receipt, the observation database and a new output path. Numeric predictions and the complete observation store remain private.

Run radiation.py and anchor.py with the same study directory and separate new JSON paths. The geodetic control uses the surveyed datum while the original pilot uses the 2022 gauge mean. Across trials compare each candidate only with its own matched control.

The original pilot.py and fresh.py are preserved under the two receipt source links. Use them together to verify the source hashes in the frozen receipt. The working copies remove unused imports.

## Record history

- 2026-12-31 · Registered the paired stage comparison and checked available river sources before running the primary cases.
- 2026-12-31 · Registered the section and current tests following the opposite responses at Martinez and Port Chicago.
- 2026-12-31 · Registered eastern branches before the inland replay, then a prospective launch. Two parallel shoals ran dry in spin-up. Before a fresh receipt, registered two alternatives using a gradual start and a deeper split.
- 2026-12-31 · At 03:25:22 UTC the first private 14-day issue was locked. Registered transverse storage and mixed conveyance before running that trial.
- 2026-12-31 · The transverse comparison was smaller than the time-step sensitivity. Registered passive wave transmission at the two inland ports before running those cases.
- 2026-12-31 · After 175 boundary runs, registered independent tidal boundary tests using one gauge at a time and withholding that gauge from level scoring.
- 2026-12-31 · Completed the historical comparisons and sealed the first separate forecast for later verification. Left all public fields unchanged.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/san-pablo-native-20261231.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/san-pablo-native-20261231.json)
