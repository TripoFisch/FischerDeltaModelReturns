"""Small projections for analyst inspection, no image redistribution."""

import base64
import io

from PIL import Image, ImageDraw

from ox_map import PLAN, load, location, receipts


def draw(k):
    a, t = load(k)
    im = Image.fromarray(a[:3].transpose(1, 2, 0))
    pen = ImageDraw.Draw(im)
    for label in ("TFB", "ORF", "WQ4", "WQ5"):
        x, y = ~t * location(label)
        if 0 <= x < im.width and 0 <= y < im.height:
            pen.ellipse((x - 8, y - 8, x + 8, y + 8), outline="#ffef11", width=2)
            pen.text(
                (x + 12, y - 13),
                label,
                fill="#ffef11",
                stroke_width=1,
                stroke_fill="black",
            )
    pen.line(
        (12, im.height - 18, 12 + 100 / t.a, im.height - 18), fill="white", width=4
    )
    b = io.BytesIO()
    im.save(b, format="JPEG", quality=85)
    print("!" + base64.b64encode(b.getvalue()).decode("ascii") + "!")


if __name__ == "__main__":
    receipts()
    for k in PLAN:
        draw(k)
