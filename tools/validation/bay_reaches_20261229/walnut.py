"""Check the real path at the largest imposed circulation."""

import numpy as np
import json
from PIL import Image, ImageDraw, ImageFont
from matplotlib.font_manager import findfont
import habitat, dutch_map
from sherman import SCR, HERE as HERE, save


def audit():
    dutch_map.FOLDER = SCR / "walnut"
    dutch_map.ROUTES = (331, 332, 333, 336, 337, 356)
    lines, views, tr, masks, z = dutch_map.source()
    pic = Image.fromarray(views[0][2])
    draw = ImageDraw.Draw(pic)
    font = ImageFont.truetype(findfont("DejaVu Sans"), 16)
    data = {}
    for n, (r, l) in lines.items():
        samples = np.arange(30, l.length - 20, 10)
        xy = np.array([l.interpolate(t).coords[0] for t in samples])
        raw = (~tr) * tuple(xy.T)
        draw.line(list(zip(*raw)), fill="#fde991" if n == 333 else "#8deaeb", width=2)
        draw.text(
            (raw[0][len(samples) // 2], raw[1][len(samples) // 2]),
            str(n),
            font=font,
            fill="white",
            stroke_width=2,
            stroke_fill="black",
        )
        if n != 333:
            continue
        tangent = np.gradient(xy, axis=0)
        vec = tangent[:, ::-1] * [1, -1] / np.linalg.norm(tangent, axis=1)[:, None]
        offset = np.arange(-200, 201, 2)
        pts = xy[:, None, :] + vec[:, None, :] * offset[None, :, None]
        col, row = (~tr) * tuple(pts.transpose(2, 0, 1))
        p = row.astype(int), col.astype(int)
        for key, mask in masks.items():
            water = mask[p]
            widths = []
            shift = []
            for wet in water:
                if not wet.any():
                    continue
                a = np.argmin(np.where(wet, abs(offset), 1e5))
                if abs(offset[a]) > 40:
                    continue
                left = right = a
                while right < len(offset) - 1 and wet[right + 1]:
                    right += 1
                while left > 0 and wet[left - 1]:
                    left -= 1
                if not left or right == len(offset) - 1:
                    continue
                widths.append((right - left + 1) * 2)
                shift.append((offset[right] + offset[left]) / 2)
            data[key] = dict(
                width_m=habitat.record(np.array(widths)),
                signed_m=habitat.record(np.array(shift)),
                count=len(widths),
                sampled=len(water),
                center=float(np.mean(water[:, 100])),
            )
        data.update(
            axis_m=l.length,
            model_m=r["end_m"],
            model_width_m=r["width_m"],
            elevation_axis_m=habitat.record(z[p][:, 100]),
        )
    save("walnut-section.json", data)
    save(
        "walnut-imagery.json",
        json.loads((dutch_map.FOLDER / "scenes.json").read_text()),
    )
    pic.save(SCR / "walnut.png")
    print(data)


if __name__ == "__main__":
    audit()
