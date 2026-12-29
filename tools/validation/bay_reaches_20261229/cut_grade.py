"""Along-embankment transects normal to the local mapped channel."""

from walnut import dutch_map, SCR, HERE, save
from region_review import csv_rows
from addmarsh import existing
from dwr_walnut import ft
import numpy as np, json, shapely as sh
from scipy.ndimage import distance_transform_edt, label
import rasterio, hashlib
from pyproj import Transformer


def run():
    dutch_map.FOLDER = SCR / "walnut"
    dutch_map.ROUTES = (331, 332, 333, 336, 337, 356)
    lines, views, tr, masks, _ = dutch_map.source()
    with rasterio.open(SCR / "westgate25.tif") as f:
        dem = f.read(1)
        t = f.transform
        assert dem.shape == (1950, 1550)
        receipt = json.loads((HERE / "walnut-dwr-gate.json").read_text())
        assert (
            hashlib.sha256(dem.astype("<f4").tobytes()).hexdigest()
            == receipt["data_sha"]
        )
        z = dem.astype(float) * ft
        assert abs(z).max() < 100
    b = existing("oct03", "")[1]
    ll = Transformer.from_crs(4326, 26910, always_xy=True)
    ports = []
    line = lines[333][1]
    for node, faces, zs in b.breaches:
        for (cell, d), z0 in zip(faces, zs):
            # Include high ground faces next to the three original positions.
            u, v = ll.transform(*b.where(cell))
            u += (-50, 50, 0, 0)[d]
            v += (0, 0, -50, 50)[d]
            p = sh.Point(u, v)
            if line.distance(p) > 250:
                continue
            ports.append(
                dict(
                    node=node,
                    cell=cell,
                    side=int(d),
                    x=u,
                    y=v,
                    offset=line.distance(p),
                    axis=line.project(p),
                    f=line.project(p, normalized=True),
                    crest=z0,
                )
            )
    csv_rows("walnut-faces", ports)
    rows = []
    segments = []
    profiles = {}
    for n in (331, 333):
        line = lines[n][1]
        # Average local tangent over 100 m so small kinks do not duplicate crossings.
        x = np.arange(40, int(line.length) - 40, 2)
        xy = lambda shift: np.array([line.interpolate(k + shift).coords[0] for k in x])
        tangent = xy(40) - xy(-40)
        normal = tangent[:, ::-1] * [-1, 1] / np.linalg.norm(tangent, axis=1)[:, None]
        assert normal[:, 0].mean() > 0.5
        s = np.arange(-20, 152, 2)
        pts = xy(0)[:, None, :] + normal[:, None, :] * s[None, :, None]
        cc, rr = (~t) * tuple(pts.transpose(2, 0, 1))
        ix = (rr.astype(int), cc.astype(int))
        corners = z[ix]
        co, ro = (~tr) * tuple(pts.transpose(2, 0, 1))
        wet = masks["positive"][ro.astype(int), co.astype(int)]
        profiles[n] = dict(
            length=line.length,
            angle_deg=np.percentile(
                np.degrees(np.arctan2(-tangent[:, 1], tangent[:, 0])), [5, 50, 95]
            ).tolist(),
            surface=np.percentile(corners[:, s == 0], [5, 50, 95]).tolist(),
        )
        for a, r, o in zip(x, corners, wet):
            row = dict(
                channel=n,
                distance_m=int(a),
                center=r[s == 0][0],
                optical=bool(o[s == 0][0]),
            )
            for k in (40, 60, 80, 100, 120, 150):
                row["highest_" + str(k)] = r[(s >= 0) & (s <= k)].max()
            rows.append(row)
        for h in (0.50, 0.76, 1.0, 1.5, 2.0):
            width = distance_transform_edt(z <= h) * 2
            for trim in (0, 4, 10):
                depth = width[ix] > trim
                for step in (60, 100, 150):
                    # Require a continuous cross-bank transect to the interior.
                    full = (depth[:, (s >= 0) & (s <= step)]).all(1)
                    groups, count = label(full)
                    spans = []
                    for j in range(1, count + 1):
                        taken = x[groups == j]
                        spans.append([int(taken.min()), int(taken.max() + 2)])
                    segments.append(
                        dict(
                            channel=n,
                            level=h,
                            erosion=trim,
                            to_m=step,
                            total_m=int(full.sum() * 2),
                            mid_fraction=float(x[full].mean() / line.length)
                            if full.any()
                            else None,
                            first_half_m=int(np.sum(full & (x < line.length / 2)) * 2),
                            longest_m=max((b - a for a, b in spans), default=0),
                            spans=spans,
                        )
                    )
    csv_rows("walnut-transects", rows)
    save("walnut-crossing.json", dict(network=profiles, sectors=segments))


if __name__ == "__main__":
    run()
