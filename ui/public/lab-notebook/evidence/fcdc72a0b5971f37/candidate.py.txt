import json
import math
from pathlib import Path


def terrain_outline(region_dir: Path, src: dict) -> list | None:
    """Use exact terrain pixel edges only when its declared source grid matches."""
    from fdmr_plugins.flooded import KX, KY, ground

    path = Path(src["cells"])
    if path.parent != Path("ground") or not (region_dir / "ground.toml").is_file():
        return None
    data = json.loads((region_dir / path).read_bytes())
    if "bins" in data or not all(
        key in data
        for key in (
            "lon0",
            "lat0",
            "nx",
            "ny",
            "dx",
            "bed",
            "manning",
            "breaches",
            "assumptions",
        )
    ):
        return None
    block = ground.read_block(region_dir / path)
    kx = ground.raster_longitude_m(region_dir, path.stem, block)
    if kx == KX:
        return None
    # Use shared integer grid lines so adjacent cells have identical corners.
    # The original raster's angular spacing survives any discarded edge rows.
    import shapely as sh

    limit = float(src.get("below_m", math.inf))
    xs = [block.lon0 + i * block.dx / kx for i in range(block.nx + 1)]
    ys = [block.lat0 + j * block.dx / KY for j in range(block.ny + 1)]
    cells = []
    for cell, z in enumerate(data["bed"]):
        if z is not None and z <= limit:
            j, i = divmod(cell, block.nx)
            cells.append(sh.box(xs[i], ys[j], xs[i + 1], ys[j + 1]))
    merged = sh.coverage_union_all(cells)
    return [list(r.coords) for r in sh.get_rings(sh.get_parts(merged))]
