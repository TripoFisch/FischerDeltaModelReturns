# Results

The actual Rhine sea domain was wrong. The retained bathymetry has finite
positive values at all 3,827 grid points, including 21.202 m at Zierikzee,
Kerkwerve, Steenbergen and Roosendaal. The provider's separate mask marks these
locations dry, and its current, salt and temperature files contain missing
values there. Inferring wetness from bathymetry admitted these cells; downstream
publication turned missing flow into zero while retaining water geometry.

| Check | Previous | Corrected provider mask |
|---|---:|---:|
| Mesh nodes | 2,770 | 2,013 |
| Triangles | 5,246 | 3,748 |
| Represented area, km² | 8,203.866 | 5,861.259 |
| Mesh overlap with basemap nonwater, km² | 1,954.769 | 11.449 |
| Nonfinite current/salt node-hours, each | 127,933 | 0 |
| Retained hours | 169 | 169 |

All eight fields at every retained common node are bitwise unchanged, and
bathymetry is unchanged. The corrected mesh is connected, uses rebuilt field
indices, contains no provider-masked grid centres, excludes all four town
controls and unsupported Grevelingen, and retains both offshore water controls.
Grevelingen is real enclosed water, but this provider does not model it.
The remaining 11.449 km² mismatch is a cartographic overlap diagnostic at
coarse provider resolution, not a surveyed coastline error or exact wetting
boundary. No forecast or closed-domain salt-budget improvement is claimed.

The native candidate passed 21 focused tests and published 16 coherent flow
and quality files over all 169 hours. Maximum memory was 415 MiB with one
numerical thread. New checks reject horizontal/depth coordinate mismatches,
missing retained-node fields, depth-weight reuse after coordinate changes,
and invalid masks. Cache receipts bind settings and source/grid hashes;
legacy or mismatched caches rebuild. Corrupt receipt JSON refuses clearly.

**The corrected domain exposes an unresolved transport gap.** Previous cuts
for Nieuwe Waterweg, Hartelkanaal and the Western Scheldt all disappear.
Their existing seaward endpoints lie about 2,026 m, 5,192 m and 175 m from the
supported sea mesh. Those old cuts depended on false support. No endpoint is
moved and no transfer is invented. Explicit expected-channel checks now report
total and partial missing interfaces in handoff metadata and mark the cycle
degraded. At an unconnected sea outlet, native parcels are accounted as leaving
the network (`to_sea`); they do not enter the receiving sea mesh. This is not
complete regional plume transport.

Separately, the Columbia's 105 km estuary line used one 4,360.8 m mean width
for ambient symbol placement. The supported-water display constraint keeps
the along-channel position and constrains lateral placement without changing
hydraulic width, volume or parcel state. Deterministic network probes reduce
off-mask retained symbols from 2,069/14,500 to zero in Rhine and from
1,353/5,000 to zero in Columbia; 150 and 2 unsupported centreline samples are
omitted explicitly. GEOS independently checks all 23,023 retained network/mesh
positions. Actual tracer positions remain visible, with unsupported geometry
warnings. The Cowlitz's measured inflow already enters at its mouth; upstream
routing, backwater and plume physics are not added by this display repair.

The public record retains all preparation failures and the later handoff
finding. Source-coordinate comparisons and provider-domain corrections do not
establish observed current, salinity, dye or forecast skill.
