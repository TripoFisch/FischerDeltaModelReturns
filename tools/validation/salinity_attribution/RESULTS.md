# Salinity attribution: different regions need different remedies

The controlled experiment separates three actionable problems. Port Chicago
has a persistent low mean and responds strongly to incoming Martinez EC.
Interior stations retain substantial sensitivity to their starting inventory
through week two. Emmaton has a much larger tidal oscillation than observed
and runs early; neither fixed boundary nor initial-inventory scaling removes
that timing/amplitude problem. A single scalar salinity correction is therefore
not supported.

All four declared replays passed source, own-water, exact reference-parity and
inventory gates. The [complete scores](results.json), [execution receipt](receipt.json)
and [arithmetic reconstruction](arithmetic-audit.json) retain every station,
variant, day, regime and harm. The [plan](plan.json) was frozen before these new
diagnostics and interventions. All cases are reused historical conditional
comparisons; the factors are declared probes, not measured uncertainty bounds,
a calibrated ensemble or an independently validated correction.

## Controls and what the comparisons identify

The baseline reproduces the original EC-free trajectory on expanded own-solver
water. Four branches change either incoming Martinez EC after the origin or
all origin cell/node/pool/ground concentrations, at fixed factors 0.9 and 1.1.
Water, volumes, geometry, other sources, schemes and observation support stay
fixed. Initial inventory additions are recorded separately from transport
budgets. No observations choose a factor and no assimilation is applied in
these new branches.

Six previously completed own-water EC/kappa free/initialized traces and the
prescribed-EC trace on archived HYDRO remain as references. Archived-versus-own
paths also differ in expanded geometry, transfer and preceding history; this
is not a pure hydraulic-solver contrast. Both use **our transport**. The frozen
closure lacks raw DSM2 QUAL concentrations. The original 11 MB QUAL output was
recovered and hashed during follow-up, but its compatibility has not yet been
established and it has not been compared. Nothing here establishes that DSM2
QUAL shares our errors.

## Mean, timing and amplitude reveal distinct error patterns

Port Chicago's own-water mean bias is -2,535, -2,906, -2,178 and -2,685 uS/cm
in Oct 3, Oct 18, Nov 2 and Nov 17, respectively. Its reference semidiurnal
oscillation is comparatively close in timing: 0.13–0.26 hours late, with
amplitude 0.87–0.94 times observed. The mean error is a major part of the
problem; significant centered error still remains, at 1,306–1,522 uS/cm RMS.

Emmaton is different:

| Reused origin | Mean bias, uS/cm | Centered RMSE, uS/cm | M2-like amplitude / observed | Peak timing, hours; positive means model late |
|---|---:|---:|---:|---:|
| Oct 3 | +930.8 | 886.9 | 2.417 | -1.577 |
| Oct 18 | +587.2 | 1087.2 | 2.269 | -1.969 |
| Nov 2 | +785.1 | 1218.4 | 2.862 | -2.310 |
| Nov 17 storm | +152.1 | 723.2 | 2.635 | -1.964 |

Across both source and state perturbations, Emmaton's amplitude remains
2.08–3.10 times observed and timing remains 1.57–2.33 hours early. The fixed
scalings do not address that error. First verify station placement, time and
sampling representation and compare raw QUAL, then test independently
constrained channel/storage/transport changes. A new layer or dispersion
coefficient chosen to erase these scores would not establish the mechanism.

The harmonic summary fits a declared M2-frequency sinusoid, a 24-hour nuisance
oscillation and linear trend on identical available timestamps. It is a
descriptive short-window diagnostic, not a resolved multi-constituent tidal
analysis. Weak reference oscillations receive no interpretable phase. Salinity
phase reflects source timing, flow, storage, spatial gradients and mixing; it
does not uniquely measure advective travel time.

The archived-HYDRO and own-water paths show almost the same EC error pattern
in October and early November. Their differences grow in the storm but remain
small compared with the main station errors. The common error can reside in
our transport, inherited sources, geometry or initial history. It cannot be
assigned uniquely to a hydraulic solver from this contrast.

## Controlled boundary and initial-state probes

The following are matched daily-mean MAEs in uS/cm across all eight stations.
They report every perturbation, not a selected winning factor.

| Reused origin | EC-free baseline | Boundary -10% | Boundary +10% | Initial inventory -10% | Initial inventory +10% |
|---|---:|---:|---:|---:|---:|
| Oct 3 | 827.922 | 971.282 | 691.417 | 751.802 | 936.241 |
| Oct 18 | 591.128 | 757.121 | 441.568 | 604.571 | 635.132 |
| Nov 2 | 610.151 | 728.501 | 496.731 | 528.738 | 728.889 |
| Nov 17 storm | 523.133 | 660.848 | 398.279 | 583.698 | 497.745 |

The boundary +10% branch lowers aggregate absolute error in every case, mostly
through Port Chicago. It improves only **7 of 32 station-event MAEs and worsens
25**. Across accepted station-days, 101 improve, 314 worsen and 31 are unchanged.
Its interior-region MAE worsens in every case: 456.17→477.22, 156.54→174.25,
253.90→275.57 and 134.79→140.68 uS/cm. Aggregate relative error is effectively
unchanged in Oct 3, worsens from 23.059% to 23.150% in Nov 2, and improves in
the other two cases. Those harms preclude calling the aggregate reduction a
generally better boundary treatment.

Every station's daily-MAE change under boundary +10% is below. Positive is
worse. Near-zero inland changes reflect little short-term boundary influence,
not a meaningful skill difference.

| Station | Oct 3 | Oct 18 | Nov 2 | Nov 17 |
|---|---:|---:|---:|---:|
| Bacon Island | +0.24 | +0.06 | +0.14 | +0.07 |
| Middle River | +0.01 | +0.00 | +0.00 | +0.00 |
| Prisoners Point | +0.04 | +0.02 | +0.04 | -0.01 |
| Port Chicago | -1309.93 | -1275.13 | -1278.17 | -1052.23 |
| Collinsville | +79.96 | -42.78 | +222.87 | +30.94 |
| Emmaton | +32.64 | +32.87 | +39.56 | +11.70 |
| Antioch | +100.25 | +85.37 | +106.18 | +32.07 |
| Jersey Point | +4.74 | +3.10 | +2.01 | -3.54 |

Boundary -10% reverses the main tradeoff: 24 station-event MAEs improve and
eight worsen, yet all four absolute aggregates worsen because of the large
Port Chicago penalty. Initial inventory -10% improves 24 station-event MAEs
and worsens eight; its aggregate worsens in Oct 18 and the storm. Initial +10%
improves six station-event MAEs and worsens 26, with the reverse coastal/interior
tradeoff. The full receipt retains all their station/day changes.

The central half-difference of the fixed high/low pair gives a response to a
10% perturbation. Boundary response RMS is 1,197–1,441 uS/cm at Port Chicago,
but below 0.4 at Bacon Island and approximately zero at Middle River. The
week-two initial-inventory response remains 33–77 at Bacon Island, 29–39 at
Middle River and 18–36 at Prisoners Point. At Port Chicago, the initial
response has fallen to 214–321 while the continuing boundary response is
1,399–1,650 uS/cm during week two. This supports a spatially differentiated
initialization strategy, not uniform scaling of the whole Delta.

Source and state responses are not perfectly independent. Their temporal
cosine similarities range roughly 0.27–0.71 across stations and cases. These
controlled response histories help distinguish hypotheses, but the real
unknown errors can include both sources and initial state, along with other
mechanisms. No unique causal error partition is asserted.

## An important unavailable check

The planned Martinez ingestion comparison has **zero observation support in
every case**. A read-only series-table inspection confirmed that the frozen
`gauges.sqlite` contains no MRZ series; this is not an exact-match success or a
quietly dropped station. The incoming series itself exists in the frozen DSS
input at node 361, `mtz`, `/FILL+CHAN/RSAC054/EC//1HOUR/FDMR-LIVE/`.

Recover the primary MRZ record and its time, unit, depth and quality metadata
before interpreting the strong Port Chicago response as a bad boundary value.
Comparing the same source sensor is an ingestion consistency check. Independent
depth profiles, nearby stations or chemistry samples are needed to establish
whether that sensor represents the model's boundary water. The arbitrary +10%
probe supplies no evidence that measured MRZ EC should be raised by 10%.

## Evidence, physical verdict and next decision

All four cases reproduced prior own-water hashes and EC-free station values
exactly. A separate arithmetic implementation reconstructed 352 station/variant
error rows, 4,906 accepted daily model means, every shared daily mask and
aggregate, 192 reference station series, paired response magnitudes and origin
inventory additions. Maximum score difference was zero; the largest recomputed
normalized network residual was 1.678e-9, below the fixed 1e-6 gate. Synthetic
tests independently recover known phase sign/amplitude under gaps and check
source/state immutability and inventory additions.

There are 446 accepted station-days per variant; the same two Bacon Island
storm days remain excluded from daily means. Their available observations
remain in quarter-hour metrics. Observations are latest revisions, screened
only for finite nonnegative EC here; complete measurement-quality flags are
not established. All cases are reused. EC-volume is a proxy, not kg salt.
Fixed old depth-averaged geometry, inherited dispersion, known future forcing
and dry modeled ground prevent operational 14-day or flood-salt conclusions.

The numerical experiment is valid and identifies useful sensitivities.
**No new predictive correction is promoted.** The next sequence is:

1. Verify time, station, geometry and input compatibility of the recovered raw
   DSM2 QUAL output, then add it to the same matched masks.
2. Recover MRZ boundary observations and sensor representation, keeping
   ingestion agreement separate from independent boundary-chemistry evidence.
3. Audit Emmaton station/time representation and the matched transport signal;
   only then test targeted, independently constrained storage or mixing changes.
4. Test regional initialization that respects long interior memory and coastal
   boundary dominance, using prospective or genuinely untouched evaluation.

The four replays used 524.151 service CPU seconds and 1,212,407,808 bytes peak
memory within one CPU/8 GiB. Scoring used 1.054 CPU seconds and 28.9 MB peak.
The worker was restored and the weather timer/collection remained active.
Frozen replay signature:
`6e4a54f6ab087c7c6235fde10cc03a170f43078c69afc5dfaac931652af614e8`.
All raw traces, the unchanged c1 replay source, separately versioned c2 scorer
and source hashes are retained under
`/srv/fdmr-compute/research/whole-system-20261204c/`.

The raw QUAL follow-up reference, **not used in this scored experiment**, is
`/srv/fdmr-compute/research/whole-system-20261204c/reference-qual.dss`, SHA256
`0f9a29d1b8d36550eb7ac2bee583dc7019237a424d77c848dc619bca5b023e1c`.
