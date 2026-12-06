# Passive elevation checks

`fdmr_geo.elevation` checks the existing quantity contract's `level` and
`bed_level`. It does not solve momentum, adjust a model state, fit a datum offset
or force coastal and inland water levels equal. The diagnostic runner in
`tools/validation/elevation_checks` uses the same code in three regions.

Each height carries SI units, a vertical reference and its spatial scope,
realization/epoch/tide system where known, UTC time support, spatial support,
source evidence, quality and optional uncertainty. Local MLLW or MSL needs a
station-specific scope. Gauge height without its dated zero is not an absolute
height. Wrong units, unknown reference, incompatible time/spatial support,
missing values and unknown QC are refused. Suspect observations require an
explicit secondary view. Identical nominal datum names can support a nominal
diagnostic, but unspecified realization, epoch and tide system remain visible.

For simultaneous endpoints on a documented waterway path, the signed surface
gradient is `(upstream level - downstream level) / along-water distance`. Zero
and reverse gradients are retained. This is not the positive friction/bed slope
used by uniform-flow routing, and it does not by itself predict current speed.
A projected endpoint outside the mapped reach or a badly displaced gauge does
not supply a defensible along-water distance. Distance and geometry uncertainty
are separate from water-level uncertainty.

The uncertainty of a height difference includes covariance:
`variance = sigma_up² + sigma_down² - 2 covariance`. Missing covariance is not
silently replaced with zero. A supplied local datum transform must name its
source and target references, exact spatial support, ordered integer UTC validity bounds, source
evidence, offset and offset uncertainty. It never derives an offset from the
model residual. Transform uncertainty also requires the input/offset covariance.
No actual field transform is admitted by the first experiment.

SWOT ingestion now explicitly selects RiverSP D and retains the original pass
QC, signed slope, uncertainties, granule/pass/SWORD identity and hashed CSV.
Quoted CSV, gaps, nonfinite values, missing/unsupported units and conflicting
same-time passes are handled explicitly. An explicit bad, unknown-QC or fill revision at a
known time replaces a formerly valid stored value with a gap; it cannot leave a
stale good value active. Explicit reach/product identity mismatches are refused.
The product's WSE reference is mean-tide EGM2008,
not NAVD88 or NAP. Granule start/end times are retained but are not claimed to be
the averaging bounds of a particular reach. Original uncertainty fields are not
declared total measurement error. See [Hydrocron fields](https://podaac.github.io/hydrocron/user-guide/fields/)
and [PO.DAAC datum guidance](https://podaac.github.io/tutorials/quarto_text/SWOT_Datum.html).

The existing public SWOT width check keeps its 60-day median operator and adds
good/suspect/unknown pass counts. That compatibility output still includes old
unqualified values; its support label prevents treating it as dynamic level
validation. The separate passive experiment uses stricter source-QC views.

The first report retains the frozen November 21–28 UTC window, all source failures,
unavailable Sacramento datum ties and region-specific limitations. This work
improves provenance and rejection of unsupported comparisons. It does not claim
better flow, flood extent, salinity or forecast skill. Balanced initialization,
surveyed stage-volume curves and pass-time model operators remain under
[#254](https://github.com/TripoFisch/FischerDeltaModelReturns/issues/254),
[#200](https://github.com/TripoFisch/FischerDeltaModelReturns/issues/200) and
[#212](https://github.com/TripoFisch/FischerDeltaModelReturns/issues/212).
