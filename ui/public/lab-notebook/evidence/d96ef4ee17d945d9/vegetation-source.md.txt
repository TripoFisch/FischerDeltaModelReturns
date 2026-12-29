# Tracing the Dutch cylinder runs

## Independent records

* [Archived workbook, version 1](https://doi.org/10.5281/zenodo.13980276)
  supplies the raw comparison. Use only the Data worksheet and
  the registered row range. Verify the file byte digest in the
  extraction script. The [other flume inventory](../bay_rapid_bed_20261229/sources.json)
  gives the full receipt.
* [Final article, Table 3](https://agupubs.onlinelibrary.wiley.com/doi/10.1029/2024WR039242)
  also gives 265 vegetation observations and 48 in the Meijer and
  van Velzen group. The archive row count alone gives no assurance
  of exactly the same selection.
* [Huthoff, chapter 4, section 4.5](https://ris.utwente.nl/ws/files/6086408/thesis_Huthoff.pdf#page=75)
  specifies the three stem lengths and two densities and describes
  the acoustic velocity profiles. The groups contain 24 cases each
  with 64 or 256 cylinders per square metre. Diameters are 8 mm.
  Heights are 0.45, 0.90 and 1.50 m. A separately reported set of
  natural reed runs has a different diameter and foliage and
  cannot be treated as these smooth cylinders.
* [Baptist, Appendix A, printed pp. 180–181](https://repository.tudelft.nl/file/File_001cd17f-75ed-4420-8c6d-3da7ea4ae856)
  lists 48 test identifiers, dimensions and measured operating
  conditions for Meijer 1998b. That is the independent check on
  dimensions requested in the plan. It is a second publication
  of the experiment, not an independent set of measurements.

## Slope caveat

Huthoff describes errors measuring water-surface slopes and
recalculating slopes using the deep velocity and the expected
cylinder drag. This procedure couples the nominal driving force
to observations from the same flow. A Chézy coefficient can
likewise encode the very velocity a test is meant to predict.
Even strong agreement between such tables cannot establish
a prediction from independent forcing. The audit tests
arithmetic consistency and distinguishes the identity of the
experiment from the independence of the inputs.

## Findings and independent checks

In Excel rows 177 through 443 of the workbook, only rows
221–268 meet the independently registered geometry limits.
Both width reconstructions yield 3 m to floating-point
precision. The depth range 0.99–2.50 m and slope range
0.055–0.205% differ from the rounded source summary. Only
26 slopes fall strictly within or at the two printed limits.
The quantity called d / std in column N equals hydraulic
radius over standard deviation, not depth over standard
deviation. Its 5.06–36.78 range agrees with the published
5.1–36.8. The true depth ratios are 11.74–97.58. Every
discharge is numerically indistinguishable from velocity
times depth times 3 m. The two quantities provide one target.

A first pass accepted cylinder combinations producing a
surface standard deviation within one percent of the
reported value. That was sufficient in 32 cases. In the
other 16, sparse 0.90 m stems and dense 0.45 m stems both
fit. In a second pass the column headed x agreed exactly
with cylinder plan fraction at five decimal places for
only one geometry per row. Its two values group the two
densities. This association is inferred, then checked
against the separate publication. The result is eight
records per height and density combination. No geometry
assignment uses velocity or row order.

At those dimensions and the same depth, 46 of 48 velocities
match distinct Baptist test numbers within the reporting
precision of the table. Their slopes agree with the velocities
and reported Chézy factors at the same precision. This is
consistent with reuse of the same velocity data. It does not
identify which pressure records entered the later compilation.

| Workbook row | Unique Baptist geometry and depth | Archive speed | Appendix speed |
| --- | --- | --- | --- |
| 246 | Meijer 26 | 0.554 m/s | 0.544 m/s |
| 260 | Meijer 40 | 0.961 m/s | 0.861 m/s |

The same disputed digits appear in the
[other repository copy](https://www.vliz.be/imisdocs/publications/ocrd/97/267597.pdf)
of the thesis. This checks transcription across two sources,
not the accuracy of the apparatus. Retain the workbook unchanged,
flag both differences and report sensitivity to excluding
those two conditions. Do not select between values by fit.

## Reproduction

1. In an isolated research workspace, save the public XLSX as
   `$RESEARCH/build/rapid-bed/measurements.bin`. The two scripts
   require openpyxl and NumPy. Provide a private `$MC/baptist.json`
   for the cross-check. Transcribe the 48 consecutive Meijer 1998b
   rows from Baptist Table A.1, printed pp. 180–181, as a JSON
   array of numerical lists. Each list contains the eight numerical
   columns in table order, starting with integer trial number.
   Do not include the flexible reed or subsequent studies.
2. From this study, run `python -Bu vegetation_source.py` and
   `python -Bu vegetation_coverage.py`. The first check derives
   plan width from the hydraulic radius, infers sets of possible
   heights and densities from the surface standard deviation
   and compares unambiguous rows. The second checks the additional
   area information in x. Depth and speed checks allow half a
   last printed unit, 0.005 m and 0.0005 m/s respectively.
3. Only the numerical subset of the Zenodo archive, row keys
   and consistency checks are included in the evidence.
   Chen and coauthors' 2024 compilation is distributed under
   [Apache 2.0](https://www.apache.org/licenses/LICENSE-2.0).
   Numerical labels, unit checks and the comparison with the
   separate publication were added in this investigation.
