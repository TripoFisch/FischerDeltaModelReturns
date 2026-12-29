"""Project independent image samples at fixed intervals along named reaches."""

from feeder_photo import (
    GROUPS,
    MAP,
    SCR,
    HERE,
    channels,
    save,
    Image,
    ImageDraw,
    np,
    hashlib,
    json,
)
from coupled import history
from region_review import CASES, csv_rows
import shapely


def xy(p, d):
    xmin, ymin, xmax, ymax = map(float, d["bbox"].split(","))
    x, y = MAP(*p)
    return ((x - xmin) / d["step"], (ymax - y) / d["step"])


def bearing(line):
    length = line.length
    xx = np.linspace(0, length, round(length / 100) + 1)
    p = np.array([line.interpolate(t).coords[0] for t in xx])
    jumps = np.diff(p, axis=0)
    alpha = np.arctan2(jumps[:, 1], jumps[:, 0])
    d = np.degrees(np.diff(np.unwrap(alpha)))
    # Ignore changes below ten degrees when counting reversals of curvature.
    sign = np.sign(d[abs(d) >= 10])
    return dict(
        segment_m=round(length / (len(xx) - 1), 3),
        turn_deg=abs(d).sum(),
        maximum_deg=abs(d).max(),
        inflections=int((np.diff(sign) != 0).sum()),
        sinuosity=length / np.linalg.norm(p[0] - p[-1]),
    )


def links():
    p = json.loads((HERE / "west-photo.json").read_bytes())
    g = channels()
    marks = []
    rows = []
    for region, keys in GROUPS.items():
        for cid in keys:
            node, line = g[cid]
            rows.append(
                dict(
                    channel=cid,
                    up=node["up"],
                    down=node["down"],
                    L=line.length,
                    width=node["width_m"],
                    layer_bottom=node["bottom_m"],
                    n=node["manning"],
                    dispersion=node["dispersion_m"],
                    **bearing(line),
                )
            )
        for method in ("naip", "usgs"):
            key = region + "-" + method
            d = p[key]
            if "error" in d:
                continue
            path = SCR / ("wet-" + key + ".jpg")
            assert hashlib.sha256(path.read_bytes()).hexdigest() == d["sha256"]
            img = Image.open(path).convert("RGB")
            draw = ImageDraw.Draw(img)
            for cid in keys:
                node, line = g[cid]
                for n, distance in enumerate(np.linspace(0, line.length, 11)):
                    m = line.interpolate(distance).coords[0]
                    a = np.array(line.interpolate(max(0, distance - 25)).coords[0])
                    b = np.array(
                        line.interpolate(min(distance + 25, line.length)).coords[0]
                    )
                    lateral = ((b - a) / np.linalg.norm(b - a))[::-1] * [-1, 1]
                    x, y = xy(m, d)
                    marks.append(
                        dict(
                            source=key,
                            channel=cid,
                            section=n,
                            x=x,
                            y=y,
                            ground_step=np.linalg.norm(
                                xy(np.array(m) + lateral, d) - np.asarray([x, y])
                            )
                            ** -1,
                        )
                    )
                    for side in (1, -1):
                        pt = np.asarray(m) + side * lateral * node["width_m"] / 2
                        u, v = xy(pt, d)
                        draw.ellipse(
                            (u - 3, v - 3, u + 3, v + 3), outline="#ffff10", width=2
                        )
                    draw.ellipse((x - 2, y - 2, x + 2, y + 2), fill="#ff4754")
                    if n in (2, 5, 8):
                        draw.text(
                            (x + 10, y),
                            str(cid),
                            fill="white",
                            stroke_width=2,
                            stroke_fill="#111111",
                            font_size=24,
                        )
            img.thumbnail((790, 790))
            img.save(SCR / (key + "-view.jpg"), quality=92)
    csv_rows("wet-geometry", rows)
    csv_rows("wet-profiles", marks)


def water():
    rows = []
    for c in CASES:
        st = history(c)[0]
        w, _, g, i, e = st[:5]
        for loc, channels_local in GROUPS.items():
            for ch in channels_local:
                j = g.channel_ids.index(ch)
                for key, a, b in [
                    ("previous", i - 600, i),
                    ("first", i, i + 288),
                    ("whole", i, e),
                    ("late", i + 7 * 288, e),
                ]:
                    up, down = w.flow[a + 1 : b + 1, j].astype(float).T
                    v = w.volume[a : b + 1, j].astype(float)
                    q = 0.5 * (up + down)
                    r = np.diff(v) - (up - down) * g.dt
                    rows.append(
                        dict(
                            case=c,
                            channel=ch,
                            period=key,
                            q=q.mean(),
                            positive=np.mean(q > 0),
                            reversals=int(np.sum(q[1:] * q[:-1] < 0)),
                            volume=v.mean(),
                            net_m3=g.dt * q.sum(),
                            gross_m3=g.dt * abs(q).sum(),
                            left_into=up.mean(),
                            right_out=down.mean(),
                            relative=abs(r).sum()
                            / (g.dt * (abs(up) + abs(down)).sum()),
                        )
                    )
    csv_rows("wet-exchange", rows)


if __name__ == "__main__":
    links()
    water()
