"""NASA/CNES SWOT satellite river observations through PO.DAAC's Hydrocron.
A global adapter.

Each SWORD river reach (about 10 km of river) is seen every few days to
weeks. Stored under source `swot`, site the reach id: width (m), wse (water
surface elevation, m), from passes Hydrocron flags good or suspect (reach_q
0 or 1), and signed slope (m/m); degraded and bad ones are dropped. The JSON
qualifier preserves QC, uncertainty, pass/product identity and the source CSV
hash. It is not a datum transformation. Old unqualified values remain unknown
quality. SWOT resolves rivers wider than
about 100 m; narrower ones are noisy.

References: ref:swot_riversp (references.toml).
"""

from __future__ import annotations

import csv
import hashlib
import io
import json
import math
from pathlib import Path
import tempfile
from urllib.parse import urlencode

from fdmr_store import Store, Value

from .http import HttpJsonClient, JsonClient
from .units import iso_utc

SOURCE = "swot"
URL = "https://soto.podaac.earthdatacloud.nasa.gov/hydrocron/v1/timeseries"
COLLECTION = "SWOT_L2_HR_RiverSP_D"
FIELDS = ("width", "wse", "slope")
UNITS = {"width": "m", "wse": "m", "slope": "m/m"}
METADATA_FIELDS = (
    "reach_id", "time_str", "reach_q", "reach_q_b", "wse_u", "wse_r_u", "width_u", "slope_u", "slope_r_u",
    "p_lat", "p_lon", "p_length", "cycle_id", "pass_id", "crid", "sword_version",
    "collection_shortname", "collection_version", "granuleUR", "ingest_time", "range_start_time", "range_end_time",
)


def quality(qualifier: str | None) -> str:
    """Old stored passes did not retain QC; never label them good retroactively."""
    try:
        meta = json.loads(qualifier or "null")
        return {0: "good", 1: "suspect"}.get(meta["reach_q"], "unknown")
    except (ValueError, KeyError, TypeError):
        return "unknown"


def parse(csv_text: str, *, collection: str | None = None, include_retractions: bool = False,
          expected_reach: str | None = None) -> dict[str, list[Value]]:
    """Decode native passes, including quoted CSV fields and explicit gaps.

Product D's WSE is on the mean-tide EGM2008 geoid, not the gauge's national
datum. Range times describe the granule, not a per-reach averaging interval.
The field uncertainty is retained as provided, not promoted to total error.
"""
    out: dict[str, dict[int, Value]] = {f: {} for f in FIELDS}
    source_hash = hashlib.sha256(csv_text.encode("utf-8")).hexdigest()
    for r in csv.DictReader(io.StringIO(csv_text.lstrip("\ufeff"))):
        if expected_reach is not None and r.get('reach_id') not in (None, '', expected_reach):
            raise ValueError("SWOT response reach differs from requested reach")
        if collection is not None and r.get('collection_shortname') not in (None, '', collection):
            raise ValueError("SWOT response collection differs from requested product")
        try:
            if r.get("time_str") in (None, "", "no_data"):
                continue
            stamp = r["time_str"]
            # Hydrocron supplies UTC. Do not interpret a naive clock locally.
            if not (stamp.endswith("Z") or "+" in stamp[10:] or "-" in stamp[10:]):
                continue
            t = iso_utc(stamp)
        except (TypeError, ValueError, OverflowError):
            continue
        raw_q = r.get("reach_q")
        try:
            source_q = float(raw_q)
            q = int(source_q) if source_q in (0, 1, 2, 3) else None
        except (TypeError, ValueError, OverflowError):
            q = None
        for f in FIELDS:
            if f not in r:
                continue
            excluded = []
            try:
                v = float(r.get(f, ""))
            except (TypeError, ValueError):
                v = float('nan')
            unit = r.get(f"{f}_units")
            if q is None:
                excluded.append("unknown_quality")
            elif q > 1:
                excluded.append("degraded_or_bad_quality")
            if not math.isfinite(v) or v <= -1e9 or (f == "width" and v < 0):
                excluded.append("missing_or_invalid_value")
            if unit != UNITS[f]:
                excluded.append("missing_or_unsupported_unit")
            if excluded and not include_retractions:
                continue
            product = r.get("collection_shortname") or collection
            meta = {"schema": "swot-pass-1", "reach_q": q, "csv_sha256": source_hash,
                    "collection": product, "unit_verified": unit == UNITS[f],
                    "spatial_support": "SWORD reach aggregate", "sample_time": stamp,
                    "averaging_interval": None,
                    "excluded": excluded,
                    "vertical_reference": "EGM2008 mean-tide" if product == COLLECTION and f == "wse" else None,
                    "source_fields": {k: r[k] for k in METADATA_FIELDS if r.get(k) not in (None, "")}}
            if q is None:
                meta["reach_q_raw"] = raw_q
            value = Value(t, None if excluded else v, json.dumps(meta, sort_keys=True, separators=(",", ":")))
            prior = out[f].get(t)
            if prior is not None and prior != value:
                raise ValueError(f"conflicting SWOT {f} passes at {stamp}; explicit revision selection required")
            out[f][t] = value
    return {f: [vs[t] for t in sorted(vs)] for f, vs in out.items()}


class SwotAdapter:
    def __init__(self, store: Store, client: JsonClient | None = None) -> None:
        self.store = store
        self.client = client or HttpJsonClient()

    def fetch(self, reach_id: str, start_iso: str, end_iso: str) -> int:
        q = urlencode({"feature": "Reach", "feature_id": reach_id, "start_time": start_iso, "end_time": end_iso,
                       "output": "csv", "collection_name": COLLECTION,
                       "fields": ",".join((*FIELDS, *METADATA_FIELDS))})
        page = self.client.get_json(f"{URL}?{q}")
        csv_text = page["results"]["csv"]
        if self.store.folder is not None:
            folder = self.store.folder / "swot"
            folder.mkdir(parents=True, exist_ok=True)
            raw = csv_text.encode("utf-8")
            path = folder / (hashlib.sha256(raw).hexdigest() + ".csv")
            if path.exists():
                if path.read_bytes() != raw:
                    raise ValueError("retained SWOT CSV does not match its content hash")
            else:
                # A cancelled fetch must not leave a partial file under a
                # complete content hash. Each concurrent fetch owns its temp.
                with tempfile.NamedTemporaryFile(dir=folder, suffix='.tmp', delete=False) as tmp:
                    temporary = Path(tmp.name)
                    try:
                        tmp.write(raw)
                    except BaseException:
                        tmp.close()
                        temporary.unlink(missing_ok=True)
                        raise
                try:
                    temporary.replace(path)
                finally:
                    temporary.unlink(missing_ok=True)
        # Explicit bad/unknown-QC/fill revisions must replace accepted values
        # with gaps, rather than silently leaving stale good data in the store.
        data = parse(csv_text, collection=COLLECTION, include_retractions=True, expected_reach=reach_id)
        return sum(self.store.put_values(SOURCE, reach_id, f, UNITS[f], vs) for f, vs in data.items() if vs)
