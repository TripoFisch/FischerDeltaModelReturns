# Franks Tract sediment and the current that reaches the shallow bed

**Separate shallow and deep deposits reduced Holland Cut's root mean square error by 26–30% across the three replays.** Changing only the current, while leaving all the sediment available to the deep current, did very little. The main test still missed station safeguards at Rio Vista and Old River. Keep the existing model.

![Shallow and deep portions of the two study channels, their flow shares and retained material](shelf.png)

## What worked and where it failed

Values are mg/L against the existing turbidity conversions. The three Holland values are root mean square error on the October 18, November 2 and November 19 starts, in that order. Average absolute error (MAE) and root mean square error (RMSE) over all five stations are calculated separately. A loss means that one of the two errors worsened by over one percent in one station-period.

| Test | Holland RMSE | Five-site MAE | Five-site RMSE | Losses |
| --- | --- | ---: | ---: | ---: |
| Original model | 1.795 / 3.770 / 3.121 | 3.502 | 6.261 | — |
| Equal depths, two bed stores | 1.795 / 3.770 / 3.121 | 3.502 | 6.261 | 0 |
| Two stresses with a common bed | 1.813 / 3.768 / 3.102 | 3.501 | 6.261 | 0 |
| **Separate beds, primary** | **1.296 / 2.787 / 2.178** | **3.312** | **6.110** | **2** |
| Also settle at each depth | 1.303 / 2.800 / 2.191 | 3.314 | 6.112 | 2 |
| Higher terrain cut | 1.335 / 2.823 / 2.302 | 3.328 | 6.122 | 2 |
| Exclude likely pool overlap | 1.596 / 3.331 / 2.834 | 3.424 | 6.204 | 0 |
| Moving widths | 1.333 / 2.855 / 2.298 | 3.332 | 6.122 | 1 |
| Moving widths and settling at each depth | 1.336 / 2.860 / 2.303 | 3.333 | 6.123 | 1 |
| Channel 121 alone | 1.459 / 3.139 / 2.437 | 3.374 | 6.156 | 0 |
| Channel 264 alone | 1.590 / 3.349 / 2.807 | 3.421 | 6.203 | 0 |
| Last reading held constant at Holland | 0.556 / 0.823 / 0.506 | — | — | — |

The main trial improved both five-site errors in both weeks. Nevertheless on the November 2 start Rio Vista's MAE rose 1.068% and Old River's RMSE rose 1.159%. At Old River the MAE fell 1.61% on that same start and 14.60% on November 19. All observations remained in the full-period comparison. Neither metric can stand in for the other. The original one-percent limit still applies.

At Holland the short-period RMSE around 25-hour means fell from 1.190, 1.698 and 1.676 to 0.977, 1.361 and 1.368. The lag of the main tide remained near 251, 247 and 160 minutes. Even the smaller simulated amplitudes of 0.91, 1.06 and 1.33 are still large against estimated concentrations varying by only 0.09, 0.20 and 0.04 at the same frequency. This reduces the size of the error without resolving timing.

### Why the boundary matters

With the ordinary terrain cut, 121's shallow bed retained an additional 138, 204 and 209 simulated tonnes. Removing samples closer to a mapped pool point reduced its shallow area fraction from 36% to 8% and retained just 18, 37 and 27 tonnes. The later moving-width check gave much higher gains of 177, 316 and 279 tonnes on that branch. On 264 the moving-width estimate suggested almost no net change (−0.09 to +2.18 tonnes), compared with 69 to 125 tonnes from the terrain. The two methods generally agree about the direction of concentration changes at Holland while disagreeing sharply about where material is kept. Survey support is critical.

Of the registered alternatives, excluding likely pool overlap passed the numerical error tests. The two later single-branch controls did too. Using both activation orders to split the total reduction in centered squared error, the 121 change accounts for about 71% across all dates. The single-location controls test attribution. They cannot select which channels should receive the treatment. Both flanks need independent surveys and paired samples across the channel and at the adjoining pool. Test a prespecified geometry choice on other data before changing defaults.

## What changes physically?

The [earlier flow audit](../delta_holland_paths_20261230/README.md) showed that a large part of the simulated pulse at Holland Cut returned through channels along Franks Tract's eastern and southern margins. Those channels vary from deep confined paths to the edge of a shallow flooded island. The question here is whether the whole bed can reasonably surrender its deposits whenever the average current passes the threshold.

The [registered test](plan.md) applies only on 121 and 264. Split each existing cell across its width. Each portion gets its own share of the original bed. A deep passage carries more discharge per unit surface area. A shallow portion sees less current and can retain more mud. The relative depths come from the archived terrain. The formulas have no station coefficients. Applying them elsewhere would require independent information about the local bed and how the channel and storage areas are separated.

### Building the two sections

1. On the archived 10 m DWR grid use mapped water connected to junction 102 and below the chosen reference elevation. Assign each pixel to its nearest archived axis. Use pixels within half of that branch's nominal width, excluding projections beyond either end. Assign distance along the archived line to the corresponding fraction of solver length. This preserves the archive's upstream direction.
2. Compare adjacent depths on either side of the modeled Franks Tract floor, −2.3634 m. This is a reproducible screening elevation. Whether it represents a physical break in grain type or vegetation is unknown. Normalize mean depths by the cell's sampled mean. Multiply those ratios by the solver's depth each step. Surface shares times depths sum to the existing water volume over the original surface. The pool itself is unchanged.
3. All 8 cells along 121 and 12 cells along 264 have samples on both sides. Repeat with a +0.5 m elevation cut and with pixels removed wherever an archived Franks display point lies closer than the channel axis. These are two geometry sensitivities. The display point cloud is not a survey of the boundary. No channel opening has been inferred from pixels alone.
4. In a separate check take the original two bounding cross sections and their changing stages directly. At each step integrate their piecewise linear width curves. The deep strip extends to the width at the tract floor. Its area equals the integral below that floor plus the floor width times stage above the floor. The remaining width and cross section go to the shallow strip. Interpolate widths and areas to cell centers. Retain only the fractions, so absolute volumes still come from the original simulation. A dry strip or a nonmonotone section would prevent this calculation. The check uses the solver's native datum. A match to the survey datum has not been established. Before normalization, integrating the end sections and averaging along the reach differed from the solver's own volumes by up to 2.61% on 121 and 5.84% on 264. The archived water volumes are used throughout.

### Bed exchange

Let f be a strip's area share, r its depth relative to the cell's mean and K the sum of f times r^(5/3) over the two strips. Then the water shares are f r and the flow shares are f r^(5/3) divided by K. This assumes common roughness and slope with hydraulic radius proportional to depth. Total discharge is unchanged. The corresponding multiplier on modeled bed stress is r / K². This follows from velocity squared times hydraulic radius to the power −1/3. The velocity ratio is r^(2/3) / K, independent of flow sign.

The control retains the original warmup. Starting immediately after issue, divide its bed stock by surface share. Use the existing 0.13 Pa erosion threshold and capacity law, scaled to the strip area. In the shared test, pool capacities and limit erosion to the combined old stock. In the main test each strip can draw only on its own old deposits. Fresh deposits are unavailable until the next step. Split the original settling amount by area. The depth-specific alternative gives each strip its own proportion of suspended mass, then applies the original exponential settling law at the local depth before remixing.

The water column still mixes across the section each five minutes. Partitioned discharge determines shear only. This leaves the solved water, advection, mixing at junction 102, incoming concentrations and all other beds unchanged. It isolates the storage of deposits on shallow areas. It cannot simulate flow between a separate pool and the channel interior, wave-driven erosion, lateral mixing on longer time scales or vegetation. The fixed terrain cut does not simulate a moving shoreline.

## Verification

Compare exactly 17,745 historical CDEC optical readings at five gauges from the [earlier archive](../delta_mud_clock_20261230/README.md). Field instruments measure turbidity. Estimates of suspended sediment in mg/L use the original [regional relations](../../../regions/sf-bay-delta/dsm2.toml). The comparison at Holland uses 3,892 pairs from channel 117. Of these, 3,682 belong to 37 blocks of 25 hours with at least 90 of 100 possible quarter-hour observations. Remove the matched means of each block to isolate its variations. Retain all eligible observations, including extremes and sparse periods, for whole-period errors.

The first two replays cover 336 hours from 08:00 UTC on October 18 and November 2, 2026. The last covers 332 hours from noon UTC November 19. Old River lacks the first period and much of the second. Average supported periods per gauge and weight gauges equally. Report any site-period losing more than one percent in mean absolute or root mean square error. The timing check uses a 745-minute Fourier component. Optical amplitudes are weak and the estimates compare a point with a channel average. These retrospective runs share dates with prior development experiments and include revised inputs. No direct observation of erosion or sediment mass established the process.

## Reproduce the experiment

- [Geometry](geometry.json) records sampled area and depth ratios. [Replay results](results.json) give issue-state hashes, control and signed inlet budgets, each channel's retained masses and paired observation counts and scores. For each pair of values in the shelf results, the shallow part comes first, then the deep part. Geometric shares there are simple averages of cell fractions along the channel. The moving case also averages over time. The shared-stock scenario reallocates remaining bed material by area each step, so only its combined stock has a physical budget.
- [Comparison table](summary.json) holds all errors, losses and decisions. The named scenarios are uniform control, shared capacity, split inventories, separate settling, higher cut, exclusion near pool points, moving section with common settling, and moving section with depth-specific settling, plus the two exploratory single-location checks. The optical controls, eligibility rule and assumptions are in the [protocol](plan.md).

Use the same trusted Python and native Sturgeon environment as the [preceding study](../delta_holland_paths_20261230/README.md). Use the original archived W water cache, OBS historical CDEC cache, INPUT geometry archive and an empty OUT. Do not unpickle untrusted inputs. From this folder run

```sh
export PYTHONPATH="$PWD/../delta_holland_paths_20261230:$PWD/../delta_holland_mud_20261230:$PWD/../delta_mud_clock_20261230:$PWD/../delta_turner_maps_20261230:$PYTHONPATH"
python check_shelf.py
python forms.py "$INPUT" "$OUT"
cmp geometry.json "$OUT/geometry.json"
for day in 10-18 11-02 11-19
do
    python mud.py "$W" "$OUT" "$day"
    python stage.py "$W" "$OUT" "$day"
    python separate.py "$W" "$OUT" "$day" 121
    python separate.py "$W" "$OUT" "$day" 264
done
python grade.py "$OUT" "$OBS" "$OUT"
python map_shelf.py "$INPUT" "$OUT"
for item in results.json summary.json shelf.png
do
    cmp "$item" "$OUT/$item"
done
```

The scripts only write to their supplied output directories. The domain replay uses the recorded geometry file after checking its source receipts. The map redraws the profiles from the archived source grid. The nine synthetic tests cover conservation, sign reversal, the equal-depth limit, finite stocks, independent settling, moving widths, sparse data and the decision rule.

Fresh runs of the October 18 pool exclusion, November 2 primary and November 19 moving-width cases reproduced the channel arrays, stocks and signed ledgers. All three equal-depth controls matched the earlier full channel arrays by hash. The maximum relative sediment imbalance over the 30 new runs was below four parts per billion.
