# Which water does a sensor in a pump slough see?

Tom Paine Slough terminates at node 151 in the historical Delta network. Channel 185 goes west from node 151 to 152. DWR places the TPP sensor on a pump platform near its eastern end. The local channel volume and the water mixed at the pump connection can differ markedly.

The [monitoring plan, p. 57](https://resources.ca.gov/-/media/DWR-Website/Web-Pages/Programs/State-Water-Project/Operations-And-Maintenance/Files/Bay-Delta/Monitoring-Special-Study/MSS-Plan/Attachment-2---Point-Source-and-Ion-Sampling-Work-Plan.pdf#page=57) locates the instrument. The [2024 DWR circulation and depletion report](https://www.resources.ca.gov/-/media/DWR-Website/Web-Pages/Programs/State-Water-Project/Operations-And-Maintenance/Files/Bay-Delta/Monitoring-Special-Study/MSS-Final-Report/Attachment_3_MSSModelingAssumptionsDraft_ADA.pdf#page=31) distinguishes withdrawals in Table 2 from drainage in Table 3. Its revised shares of tracts 65 and 66 assigned to 151 describe diversions and seepage. Neither those shares nor the report's 2018 sensitivities establish the actual 2026 return chemistry. The [prior input audit](../../../docs/lab-notebook/entries/montezuma-terminal-source-20261229.json) traced the 3 cubic feet per second assigned flow and separate daily electrical conductance input. The [earlier exchange test](../../../docs/lab-notebook/entries/montezuma-terminal-check-20261229.json) assessed the terminal mixture. Here we trace how much of the newly supplied water can reach a sensor within the channel, without redistributing any mass between outlets.

## What the calculation found

The junction received a new input even when the channel flowed toward the pump and all new water was withdrawn. The point estimate nearest the mapped sensor takes 80.7% of its value from this node by ordinary interpolation. The previous station location takes 45.1%. A meter inside the slough need not read the junction mixture.

| Five starts at TPP, mean root mean square error in µS/cm | Original | No new salt at 151 | Return at previous control-cell concentration |
| --- | ---: | ---: | ---: |
| Junction alone | 633.32 | 475.68 | 360.77 |
| Mapped point | 575.36 | 432.75 | 358.89 |
| Earlier station point | 472.18 | 369.03 | 356.00 |
| First 197 m cell | 369.99 | 348.64 | 353.57 |
| Channel | 368.39 | 364.90 | 366.51 |
| Hold the last reading | 274.77 | 274.77 | 274.77 |

Each row uses the same 6,719 exact readings. The full channel mean is the default reporting scale. The two chemistry sensitivities give almost the same channel score. Both leave the two largest late-season channel errors untouched. The return at cell concentration wins on the channel on three starts, including an October 3 change of just 0.045 µS/cm. This limited result supports field verification of the input, without supporting any operational adjustment. A relative improvement smaller than measurement uncertainty is weak evidence.

The model calculations for all 178 other eligible site and start combinations returned identical channel errors. Direct QUAL comparisons remain limited to 12 common pairs across four other gauges. There is no matched QUAL time series at TPP. November 19 has no TPP observations in the first archive and contributes only to water accounting here. [Supplementary observations](../../../docs/lab-notebook/entries/montezuma-demand-november-20261229.json) were kept separate. No forecast claim follows from replayed histories.

## Reproduction

Use the same trusted six archives and previously [locked 43-site estimates](../delta_channel_sampling_20261231/README.md). The first pass checks digests, issue clocks, physical direction and individual water fluxes. Each start generates a control, a zero-initialized unit tag admitted solely at bc_151, an artificial fresh source and a return using the previous **unmodified** first-cell estimate. Changing concentration preserves water but alters external tracer input. Each run receives its own tracer budget. A nonlinear limiter prevents inferring the salt response by scaling the passive tag.

Use fresh private output folders for each run. Preserve all files. The lock records the creation timestamp. Reproduction checks ignore the creation time and require all other run metadata and every digest to match. The score check independently verifies every original forecast checksum, the 53 shared package inputs, the paired raw QUAL clocks and the original observation support.

```sh
export PYTHONPATH=python
study=tools/validation/delta_terminal_sources_20261231
python "$study/checks.py"
python "$study/terminal.py" "$archive" "$prior_seal" "$output"
python "$study/reconcile.py" "$archive" "$output" "$reference_package" "$summary"
python "$study/audit.py"
```

The public audit needs only the standard library and the accompanying CSV, JSON and original receipt files. It checks every mass budget, direction, terminal interpolation and published operator score. The two private passes require the project environment and the original protected field arrays. The CSV records a row per supported station, start and observation scale. Each scale compares identical target times. Use the 25-hour mean and residual terms as orthogonal squared error contributions within one case. Mean scores across cases count one vote per station and start.
