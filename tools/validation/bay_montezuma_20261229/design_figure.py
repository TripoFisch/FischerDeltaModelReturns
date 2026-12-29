"""Plot design registration and native lidar-derived height profiles for each cut."""
import json

import numpy as np
from PIL import Image,ImageDraw,ImageFont
from marsh import MC,HERE,sha
from map_survey import source,parts,load_footprint


def main():
    base=MC/"registration"
    design=json.loads((HERE/"design-location.json").read_bytes())
    snap=json.loads((HERE/"design-snap.json").read_bytes())["spots"]
    results=json.loads((HERE/"terrain-paths.json").read_bytes())
    labels=json.loads((HERE/"map-comparison.json").read_bytes())
    filename=base/"surface-fields.npz"
    assert sha(filename)==results["analysis_sha256"]
    with np.load(filename) as z:
        grids={k:z[k] for k in z.files}
    rim,at,utm=load_footprint()
    meta,groups=source(rim)
    assert meta==json.loads((HERE/"map-survey.json").read_bytes())["receipt"]
    img=Image.new("RGB",(1480,1120),"white")
    draw=ImageDraw.Draw(img)
    ink="#0a2d36"
    dim="#354f5a"
    magenta="#a00062"
    def label(x,y,t,size=18,c=ink,anchor="la"):
        draw.text((x,y),t,font=ImageFont.load_default(size),fill=c,anchor=anchor)
    scale=3.25
    x0,y0,x1,y1=rim.buffer(200).bounds
    def point(x,y):
        return 24+(x-x0)/scale,180+(y1-y)/scale
    def line(path):
        return [point(x,y) for x,y in path]
    water="#1e5c81"
    habitat="#d8e6c4"
    tidal="#72b3cf"
    colors=dict(grassland="#dbca96",leveed="#bcac94",emergent=habitat,other="#a2bc8b",
                slough=water,open=tidal,ditch="#286e7d",mud="#f2d0b5")
    for k,g in groups.items():
        mask=Image.new("L",img.size,0)
        shape=ImageDraw.Draw(mask)
        for region in parts(g):
            if region.area<=0:continue
            shape.polygon(line(region.exterior.coords),fill=255)
            for h in region.interiors:
                shape.polygon(line(h.coords),fill=0)
        img.paste(colors[k],mask=mask)
    draw.line(line(rim.exterior.coords),fill="white",width=4)
    draw.line(line(rim.exterior.coords),fill="#453932",width=2)
    for n,r in enumerate(labels):
        a=r["ref"]
        x,y=point(a["x"],a["y"])
        draw.ellipse((x-20,y-20,x+20,y+20),outline="#f7d633",width=9)
    shifts={"EB1":(-69,-33),"EB2":(70,-36),"EB5":(48,36),"EB6":(-10,59),"EB8":(-20,55)}
    for k,q in design["positions"].items():
        x,y=point(*q["UTM10"])
        u,v=point(*snap[k]["xy"])
        draw.line([(u,v),(x,y)],width=3,fill=ink)
        draw.rectangle((u-6,v-6,u+6,v+6),fill=ink,outline="white")
        dx,dy=shifts[k]
        a,b=x+dx,y+dy
        draw.line([(a,b),(x,y)],width=2,fill=magenta)
        draw.ellipse((x-10,y-10,x+10,y+10),fill=magenta,outline="white",width=2)
        draw.rounded_rectangle((a-25,b-14,a+25,b+14),4,fill="white",outline=magenta)
        label(a,b,k,18,magenta,"mm")
    label(28,17,"Bradmoor Island     /     The five cuts through the levee",36)
    label(28,70,"All five design locations have a low path across the bank. The two southern routes narrow sharply at lower elevation thresholds.",22)
    label(28,120,"Agency map and registered design",24)
    label(860,120,"Surface survey across each opening",24)
    draw.line([(78,300),(78,240)],ink,width=3)
    draw.polygon([(78,228),(70,244),(86,244)],fill=ink)
    label(78,205,"N",18,ink,"ma")
    draw.line([(590,888),(590+500/scale,888)],ink,width=4)
    label(665,912,"500 m",17,ink,"mm")
    label(505,867,"Little Honker Bay",17,dim,"mm")
    label(436,555,"Bradmoor",20,ink,"mm")
    for x,color,text in ((25,magenta,"2021 design"),(218,"#e0bd14","2024 contact"),(437,ink,"Closest old grid edge")):
        if x==437:draw.rectangle((x,962,x+14,976),fill=color)
        else:draw.ellipse((x-2,960,x+16,978),fill=color)
        label(x+26,958,text,18)
    label(28,993,"The habitat map is clipped 180 m beyond the study area.",17,dim)
    # A complete stripe is 80 m wide, centered at the plan position.
    # x follows the levee tangent, with the outside of the island at the top.
    ramp=np.array([[25,83,130],[117,174,190],[184,217,173],[246,225,163],[133,79,55]])
    knots=[-.45,.25,1,1.5,3.1]
    def rgb(h):return np.stack([np.interp(h,knots,u) for u in ramp.T],axis=-1).astype("uint8")
    for i,(k,q) in enumerate(results["spots"].items()):
        u,v=951,193+i*145
        strip=grids[k][::-1][60:181,76:325]
        chart=Image.fromarray(rgb(strip)).resize((498,121),resample=Image.Resampling.NEAREST)
        img.paste(chart,(u,v))
        label(861,v+34,k,22)
        widths=[str(r["width_m"]) for r in q["raw"]["checks"]["40"]["intervals"]["1.5"] if r["supported"]]
        label(861,v+66,"+".join(widths)+" m",16,dim)
        for x in (u+48,u+248,u+448):
            draw.line([(x,v),(x,v+121)],fill="white",width=2)
        for t in (v+20,v+100):
            draw.line([(u,t),(u+498,t)],fill=ink,width=1)
    label(999,179,"-100 m",16,dim,"mm")
    label(1199,179,"Center",16,dim,"mm")
    label(1399,179,"+100 m",16,dim,"mm")
    label(860,903,"The black lines bound an 80 m crossing. The spans at left",17,dim)
    label(860,927,"stay below +1.5 m NAVD88. A plus sign marks separate spans.",17,dim)
    bar=np.linspace(-.45,3.1,480)[None,:]
    img.paste(Image.fromarray(rgb(bar)).resize((480,16)),(864,965))
    for h in (0,1,1.5,3):
        label(864+480*(h+.45)/3.55,994,str(h)+" m",15,dim,"mm")
    draw.line([(26,1029),(1450,1029)],fill="#b5ced7",width=2)
    label(28,1048,"Sources    DWR restoration plan (2021), CDFW NAIP (2022), CDFW VegCAMP ds3221 (2024, CC BY 4.0), DWR Zone 2 lidar (2025).",17,dim)
    label(28,1078,"Derived by projection, class grouping and surface sampling. Hydroflattened water obscures submerged beds and cannot establish flow.",17,dim)
    img.save(HERE/"bradmoor-design.png")


if __name__=="__main__":
    main()
