"""Complete the field-side end of the same registered profile in the western tile."""

from windows import setup, open_source, ROOT, BRANCH
import numpy as np
from rasterio.windows import from_bounds
import shapefile
import re, zipfile, io


def neighbours():
    with zipfile.ZipFile(ROOT / "index.zip") as z:
        source = {
            p.rsplit(".", 1)[1]: io.BytesIO(z.read(p))
            for p in z.namelist()
            if p.endswith((".shp", ".shx", ".dbf"))
        }
    with shapefile.Reader(**source) as reader:
        for sh in reader.iterShapeRecords():
            a, b, c, d = sh.shape.bbox
            if a <= -121.42932760436074 <= c and b <= 38.24044 <= d:
                name = sh.record.location
                assert re.fullmatch(r"10[A-Z]{3}[0-9]{6}\.tif", name)
                yield BRANCH + name


if __name__ == "__main__":
    url = next(neighbours())
    dest = ROOT / "west.npz"
    if not dest.exists():
        with setup(), open_source(url) as src:
            assert src.crs.to_epsg() == 3717 and src.units == ("US survey foot",)
            win = (
                from_bounds(637390, 4233590, 637500, 4233720, src.transform)
                .round_offsets()
                .round_lengths()
            )
            z = src.read(1, window=win, masked=True).filled(np.nan)
            print(url, win, np.isfinite(z).sum(), z.size)
            with dest.open("xb") as f:
                np.savez_compressed(
                    f,
                    z=z,
                    transform=np.asarray(src.window_transform(win)[:6]),
                    crs=3717,
                    url=url,
                )
