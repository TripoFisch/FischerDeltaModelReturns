# Fixed meanders with and without overbank water

J. B. Wark, 1993, [Discharge assessment in straight and
meandering compound channels](https://theses.gla.ac.uk/75709/),
[University of Glasgow doctoral thesis](https://theses.gla.ac.uk/75709/1/13818426.pdf).
Physical PDF page numbers below include preliminaries. The
[document digest and audit boundaries](meander-evidence-plan.md)
apply throughout. The measurements in Appendix 5 and the two
geometry figures were checked against the page images on the
research guest. No facsimiles accompany this note.

## Wallingford

Section 5.2.1, Tables 5.1 and 5.5, Figure 5.1 and Appendix 5
(PDF pages 136–139, 398, 401, 405, 498–500) together specify a
regular 60° crossover geometry at the UK Flood Channel Facility.
The full valley is 10 m wide. The figure's 6.107 m dimension
describes the width of the meander belt, which occupies only part
of it. Two arcs per 12 m wave each turn through 120° at radius
2.743 m. The straight crossovers are 2.50 m long. Arc plus straight
travel distance is approximately 1.374 times forward distance.
The fixed trapezoid has a 0.90 m bottom width, 1.20 m bankfull
width, 0.15 m bank depth and 1:1 side slopes. Both surfaces have a
smooth mortar finish.

The paired series are B20 (17 in-bank stages) and B21 (16 above
bank). The printed stage ranges do not meet exactly at bankfull.
They cannot establish a discontinuity there. These are forced,
near-uniform flow measurements from 1989–1990. Use the second
depth column, as Wark directs on PDF page 498. It corrects for the
slope of the rig. Keep the original depth for sensitivity and
preserve each reported longitudinal valley slope, with the ×0.001
conversion. The characteristic floor slope is 0.000996.
The temperature entry and printed depth digits do not establish
an instrumental confidence interval.

The other numbered Wallingford series change to pooled or natural
sections, altered widths, intense local roughening, straight tests
or a different bend plan. A natural channel cannot be replaced
silently by this 0.90 m trapezoid. Rod arrangements differ too.
They remain outside the selected pair. Phase A straight tests
are the subject of a parallel study and supply no extra validation
rows here.

## Vicksburg

The U.S. Army Corps of Engineers Waterways Experiment Station
investigated this mechanism under CWL item 807. The
[archived U.S. hydraulic research listing](https://www.govinfo.gov/content/pkg/GOVPUB-C13-938ef43eb8d42ea590a5bdde853b2ea5/pdf/GOVPUB-C13-938ef43eb8d42ea590a5bdde853b2ea5.pdf#page=137)
corroborates the purpose of the physical program. This review
uses Wark's numerical transcription and does not claim a
separate recovery of the complete 1956 raw report. See Wark
section 5.2.3, Tables 5.4 and 5.5, Figure 5.7 and Appendix 5
(PDF pages 142–144, 276, 401, 411 and 507–509).

For the larger channel the original dimensions were a 2 ft base,
2.5 ft full top, 0.5 ft depth, 1 vertical to 0.5 horizontal banks,
16 ft wide valley and 24 ft wavelength. Use 0.3048 m per foot.
Each wave consists of two circular arcs meeting tangentially.
The assignment follows the measured groups on the smooth surface.

| Series | Sinuosity | Bend radius in m | Depth cases |
|---|---:|---:|---:|
| VB201 | 1.571 | 1.829 | 3 |
| VB204 | 1.400 | 1.865 | 3 |
| VB207 | 1.200 | 2.137 | 3 |

The final radius is 2.137 m in Table 5.4 and 2.136 m in 5.5.
Use the first and flag the 1 mm rounding difference. Use
the appendix sinuosity 1.571 rather than the 1.570 label of
Table 5.4. Check implied wavelength and sinuosity from the curves.
Each group reports the same three total depths (0.18288,
0.21336 and 0.24384 m) at valley slope 0.001. The nominal 15 °C
and date placeholders in these tables are not fresh observations.
The text mentions bankfull tests, but the selected appendix rows
only cover overbank flow.

Wark notes the unverified roughness of the grating tests and
retains only these three smooth cases. The nominal 0.012 Manning
value for the latter was itself unverified. The larger-width
and grating tests, smaller preliminary channel, Cork and Purdue
geometries remain outside this two-facility challenge. No claim
of independent stage or geometric measurement uncertainty beyond
the printed resolution is made.

## How to use the points

Predict discharge from the supplied depth and valley slope, with
an explicit allowance for the longer path in the main channel.
Avoid counting the same depth as both a boundary and a target.
Do not treat friction coefficients inferred in Wark's subsequent
bend-loss fits as independent measurements. The U.S. discharges
were visible while checking the original tables, so they can
check transfer of a fixed formula without providing a blind trial.

Run `meander_observations.py` with the same 558-page PDF and
`pypdf` 7.2.0 on the guest. The parser checks series markers,
number of rows, units, route and cross-section consistency.
The dated data arrays are plain numerical reductions. Repeated
depths and nearby flows remain together by physical geometry.
