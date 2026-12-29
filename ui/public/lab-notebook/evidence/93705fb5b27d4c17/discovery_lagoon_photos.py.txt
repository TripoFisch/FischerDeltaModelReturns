"""Orthorectified context and interior control from the same 2022 USDA service."""
from datetime import datetime,timezone
from tp_map_image import query
from fetch_labels import field
from marsh import HERE,sha,save

AREAS={"lagoon":((621000,4194200,625000,4198200),(1000,1000)),
       "inner":((621300,4194400,623300,4196400),(800,800))}


def main():
    receipts={}
    for name,(box,size) in AREAS.items():
        path=HERE/("discovery-"+name+".png")
        link=query(box,size)
        raw=field(path,link,4_000_000)
        assert raw and raw[:4]==b"\x89PNG"
        receipts[name]=dict(url=link,file=path.name,sha256=sha(path),bounds=box,size=size,
                   source="USDA NAIP 2022 via CDFW",crs="EPSG:26910",
                   retrieved=datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"))
        print(name,len(raw))
    save("discovery-lagoon-photos.json",receipts)


if __name__=="__main__":main()
