"""Two unmarked aerial details around the registered DWR station locations."""
from datetime import datetime,timezone
from tp_map_image import query
from fetch_labels import field
from marsh import HERE,sha,save

SITE={"DBI":(-121.586723,37.917652),"DBD":(-121.6025,37.8928)}
BOX={"DBI":(624110,4197520,624350,4197720),"DBD":(622640,4194640,623120,4195040)}

def read():
    result={}
    for k,bbox in BOX.items():
        size=(840,700)
        link=query(bbox,size)
        file=HERE/("discovery-"+k.lower()+".png")
        data=field(file,link,4_000_000)
        assert data[:4]==b"\x89PNG"
        result[k]=dict(file=file.name,url=link,bounds=bbox,size=size,source="USDA NAIP 2022 via CDFW",
            crs=26910,retrieved=datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),sha=sha(file))
        print(k,len(data))
    save("discovery-site-images.json",result)

if __name__=="__main__":read()
