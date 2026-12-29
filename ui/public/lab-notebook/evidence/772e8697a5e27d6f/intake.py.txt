"""Check station, clock, wet coverage, units and source hashes before timing analysis."""

from acquire import RAW, SITES
from observation import check, checked, finish, noaa
from usgs_read import archive

if __name__ == "__main__":
    check("support")
    check("request")
    proofs = {p.name[:-6]: checked(p.name[:-6]) for p in sorted(RAW.glob("*.proof"))}
    assert len(proofs) == 23
    sites = {s: noaa(s)[-1] for s in SITES}
    field = {s: info for s, info, _ in archive()}
    finish("support", sources=proofs, noaa=sites, usgs=field)
