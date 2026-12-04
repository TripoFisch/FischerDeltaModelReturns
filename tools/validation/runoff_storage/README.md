# Continuous runoff storage: improvement with an unresolved physical budget

The fixed soil-storage experiment improves Dry Creek's runoff response over the
current CN77 fallback, including a separate January 2026 month. It is **research
only**: the primary case still loses to persistence in both November storms and
underestimates January volume and peak. No production runoff parameters changed.

## Actual matched results

RMSE in m³/s; smaller is better. Each row uses exactly the same valid USGS hours
for its models. The November forcing pairs are two views of the same two events,
not four independent validations.

| Window and observed forcing | Supported hours | Current CN | Fixed primary soil case | Pre-origin persistence | Raw NWM |
|---|---:|---:|---:|---:|---:|
| Nov 18–23, Stage IV | 73/120 | 62.635 | 13.396 | **1.583** | unavailable |
| Nov 18–23, native MRMS | 73/120 | 68.152 | 16.942 | **1.583** | unavailable |
| Nov 29–Dec 3, Stage IV | 91/91 | 3.168 | 0.650 | **0.086** | 0.441 |
| Nov 29–Dec 3, native MRMS | 91/91 | 4.710 | 1.014 | **0.086** | 0.441 |
| Jan 1–Feb 1, gridMET | 743/744 | 29.256 | **10.873** | 18.213 | unavailable |

The second November window loses its last five requested hours because PET was
unavailable after Dec 3 07Z. Every model loses the same tail. Its numbers therefore
differ from the earlier 96-hour [runoff diagnostic](../storm_runoff/README.md).
Strict 72-hour-history NWM storm flow has only 56 common hours there: it is
effectively the no-new-storm baseline, RMSE 0.108, against the primary's 0.828
(Stage IV) or 1.289 (MRMS). No missing NWM archive was fabricated.

January's primary MAE falls from CN's 10.98 to 4.53 m³/s, versus persistence's
6.65. All 27 declared soil sensitivities beat CN and persistence in January
(RMSE range 10.13–17.48). That robustness is useful, but they are sensitivity
cases, not calibrated ensemble probabilities. The primary's covered total
volume is **14.88 million m³ against 23.06 million m³ observed**, and its covered
peak is **55.81 against 102.22 m³/s**. November timing is censored by gaps or a
tied observed peak; January has one missing hour. No peak-arrival or recession
timing improvement is established.

There is a crucial qualification: unchanged CN on the **21.46% unsupported soil
area produces 89.46% of January's predicted storm-excess volume**, and 83.56–100%
across the November forcing cases. The soil model greatly reduces excess water
from the parameterized area, but better total scores do not establish that all
its storage and loss pathways are physically right. Selecting the best unknown-
area treatment from these outcomes would be tuning; we did not do that.

## What changed in the research model

The [plan](plan.json) was frozen before these model scores and before acquiring
January gauge outcomes. The primary uses representative mapped conductivity,
initial field capacity, and unchanged CN77 on unsupported area. The other
combinations use NRCS low/high conductivity, initial wilting/satiated states,
and zero/all-rain runoff bounds on unsupported area: 27 combinations in total.
The existing 7.9-hour triangular routing and 842.9 km² catchment remain fixed.

The model follows the [HEC deficit-and-constant loss structure](https://www.hec.usace.army.mil/confluence/hmsdocs/hmstrm/canopy-surface-infiltration-and-runoff-volume/infiltration/deficit-and-constant-loss-model):
rain first fills the soil deficit; after saturation, incoming water passes to
deep loss at the mapped rate for the remaining fraction of the hour; excess
becomes runoff. Available soil water supplies ET. Storage persists through dry
days without an arbitrary event reset. **There is no gravity drainage during
dry hours, no groundwater return flow, and no channel transmission loss.** This
is a continuous deficit state, not a complete draining soil/groundwater model.
Its constant pre-origin base flow also cannot reproduce changing groundwater
discharge.

USDA SSURGO queries intersect all 210 actual production catchment sample points,
covering 96 mapunits. Official component percentages give 166 usable profiles
covering 78.54% of the area; 4.18% of the total area has a usable profile that
ends before its nominal depth limit. Profiles extend to 1 m or reported bedrock,
with contiguous parameterized horizons, integrated water capacity and harmonic
vertical conductivity. [NRCS definitions](https://sdmdataaccess.nrcs.usda.gov/documents/TableColumnDescriptionsReport.pdf)
specify volumetric water percentages and conductivity in μm/s; conversion is
percent/100 and μm/s × 3.6 = mm/h. These are mapped estimates/ranges, not local
soil-water measurements. Rock outcrop, rockland, water, mined land and missing
profiles remain explicit rather than being renormalized away. No correctly
matched NLCD impervious layer or measured initial root-zone state was obtained.

An apparently convenient EPA StreamCat watershed was rejected: it covered
2,332.97 km², while this divergence-aware catchment is 842.9 km² (USGS documents
about 839 km²). Its soil/impervious averages would describe the wrong area.

[gridMET](https://www.climatologylab.org/gridmet.html) supplies short-grass
reference PET, uniformly allocated across its documented 07Z-to-07Z daily
intervals. Actual ET is limited by stored water; reference PET is not measured
catchment ET. January has 61 days of preceding weather initialization; November
has 10 days. Observed/revised weather is known throughout each replay, so these
are response diagnostics, **not forecasts reconstructed as issued**. January is
separate temporal-transfer evidence at the same gauge; earlier CN evaluations
may have included its dates.

## Reproduction and checks

The compute run used an isolated source copy, one CPU, an 8 GiB limit, and a
ten-minute timeout on CT100. It succeeded within two adjacent journal seconds;
the transient unit disappeared before precise CPU/memory accounting was read.
The standard research worker was restored. Weather capacity and live models
were unchanged.

From the repository root, with its Python dependencies installed:

```sh
python -c "import gzip,pathlib; pathlib.Path('storage-inputs.json').write_bytes(gzip.decompress(pathlib.Path('tools/validation/runoff_storage/results/inputs.json.gz').read_bytes()))"
python tools/validation/runoff_storage/run.py storage-inputs.json tools/validation/runoff_storage/plan.json NEW_OUTPUT_DIRECTORY
python tools/validation/runoff_storage/analyze.py NEW_OUTPUT_DIRECTORY/results.json NEW_OUTPUT_DIRECTORY/trajectories.npz storage-inputs.json independent-analysis.json
```

[Primary results](results/primary.json) retain the original compute bytes.
[Analysis](results/analysis.json), the separate
[independent review](results/independent-review.json), and the
[receipt](results/receipt.json) document all comparisons and hashes. Independent
recomputation verified 163 model/cohort score sets (978 metric values), raw
quarter-hour gauge aggregation, and common masks. Eight tests cover conservation,
units, harmonic conductivity, partial-area support, state persistence, routing
tails, and independence from future gauge truth. Every simulated soil step and
full routing tail closes to numerical precision; that accounting does not turn
the unsupported area's unknown retained/lost water into a measured flux.

The compact compressed inputs support offline reproduction. Original public
source bytes are retained on compute at the path recorded in the
[source manifest](results/source-manifest.json), including query URLs/SQL and
acquisition timestamps. Trajectories remain alongside the compute result and in
local experiment outputs; they are omitted from Git. Source preparation is
provided by [fetch_soils.py](fetch_soils.py) and [prepare.py](prepare.py).

The next physical work should resolve rock/soil connectivity and channel losses,
then add independently constrained gravity drainage and delayed groundwater
return. Both mechanisms must be tested across dry autumn and wet winter cases;
January's under-response cannot justify adding water to November's already
excessive response. More independent catchments, complete event hydrographs,
and absolute initial soil-water observations are needed before promotion.
