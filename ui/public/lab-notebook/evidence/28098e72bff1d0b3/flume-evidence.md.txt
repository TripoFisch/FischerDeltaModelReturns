# A measured right-angle laboratory junction

The selected study is Junying Qu's 2005 Concordia University doctoral
thesis [Three-dimensional turbulence modeling for free surface flows](https://spectrum.library.concordia.ca/id/eprint/8653/1/NR09965.pdf),
chapter 9. The physical measurements are distinguished from the
numerical studies elsewhere in the thesis. Read section 9.2, figures
9.2 and 9.3, and tables 9.1, 9.2, 9.4 and 9.6. Retrieve the published
table pages as numbered in the thesis, starting at pages 151, 152,
161 and 169. Accessed 29 December 2026 UTC.

The horizontal Plexiglas main and branch flumes are 610 mm wide,
with 305 mm high walls. There are 2.794 m upstream of the near
branch edge and 2.794 m downstream of the far edge. The tee itself
is 610 mm long. The branch extends another 2.794 m. Honeycombs
conditioned the inflow and two downstream control gates set the
outflow depths. An assumed roughness range of 0.008–0.010 for
acrylic would be consistent with the
[open-channel monitoring reference, appendix A.4](https://support.industry.siemens.com/cs/attachments/109955052/OCM_measurement_reference_guide.pdf#page=47).
This is a material reference, not a measured loss in the Qu apparatus.

V-notch measurements carry a stated maximum discharge error of 3%.
The surface gauge resolution is 0.1 mm. A published increment of
0.001 width represents 0.61 mm. Its half-step rounding allowance is
0.305 mm. The within-section spread can be about 18 mm, well beyond
either rounding or instrument resolution. Lateral pressure differences,
disturbance and measurement variation can all contribute. A spatial
standard deviation across a section is not a measurement of instrument
precision. The short outlets may not permit recovery. No exact measured
downstream gate elevations are available here. The two finisher sections
near three widths provide local boundary support instead.

The [St. Anthony Falls dataset](https://experts.umn.edu/en/datasets/bifurcation-experiments-timeseries-images-topographic-scans-st-an/)
has direct discharge and surface support, but the moving bed and
depositional behavior complicate this specific fixed geometry test.
A [published PIV bend experiment](https://www.mdpi.com/2073-4441/11/4/659)
provides complementary velocity structure. It cannot test how the total
water divides between two outlets at a right-angle branch. The Qu
apparatus directly constrains both branch allocation and internal stage.

## What was accessible

The direct guest request to the source PDF returned HTTP 403. The
public web index exposed the thesis text and numerical tables.
Only derived cross-section summaries, checksums of the selected
numeric facts and the reduction script are included. No checksum
is claimed for the entire thesis file. We could not inspect the
scanned original tables in this run. Treat indexed extraction as
provisional until a second reader compares it to the scans.

The published condition table contains five cases. The accessible
table text ended during the velocity table for the third case, so water profiles for the last two, 67.2% and 83.8%,
are unavailable for this test. Do not substitute data from the text,
interpolate them or treat them as independent holdouts. The three
available side-flow fractions are 14.9%, 30.8% and 40.9%. Multiplying
each by the tabulated inflow recovers the branch discharge within
the half-increment of table precision.

## Reproduce the section reductions

1. Use each cited water-profile table only. The coordinates are
   normalized by the same width. The main flow goes towards decreasing
   X with X=0 at the upstream branch corner, and the branch towards
   decreasing Y with Y=0 on the main-channel bank.
2. The variable `SELECT` in `flume_sections.py` lists the exact
   X/B and Y/B locations. Use four common main and six common branch
   transects per case, including both outlet sections. Select the
   upstream section nearest +0.21 widths. This avoids an incomplete
   sequence of upstream X coordinates in the indexed second table.
   No section has been inferred from adjacent positions. The branch
   profiles overlapping the repeated ordinate at −0.893 in the third
   table have been omitted for all three cases.
3. Prepare a working JSON object with top-level keys `low`, `med`
   and `high`. Within each, use keys such as `x0.213` or `y-1.230`.
   Values are ten pairs of quoted three-decimal strings, transverse
   coordinate as positive distance from one wall divided by width and
   vertical coordinate Z/B. Use increasing Y/B for a main profile and
   increasing −X/B for a branch profile. Keep the three decimal places.
4. Run `python -Bu flume_sections.py "$MC/flume-input.json"` in the
   isolated study. It checks for monotonic and full-width support,
   endpoint coverage, positive sub-wall water, matching flow precision
   and every selected section. It uses linear integration between
   points with the closest point extended to each wall. Retain the
   arithmetic mean, median and widthwise spread for sensitivity tests.
   The receipt hashes the normalized JSON in sorted compact form.
   The resulting [section means](flume-sections.json) are sufficient
   to repeat all subsequent flume simulations.

The control sections are separated from the independently observed
internal levels. An exercise prescribing the two tail levels may judge
the flow split and inner surface. A separate exercise prescribing the
split may judge only differences in surface height.
