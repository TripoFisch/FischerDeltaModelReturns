"""Measured topography classification and the registered geometric uncertainty."""
import json

import numpy as np
from PIL import Image,ImageDraw,ImageFont

from inlet_area import HERE,WORK,ACRE,USFT


def study():
    data={k:json.loads((HERE/f"inlet-area-{k}.json").read_bytes()) for k in (4,6,8)}
    src=data[6]["source"]
    x0,_,_,y0=src["bbox"]
    base=np.load(WORK/"inlet-central.npz")
    ny,nx=base["base"].shape
    width=444
    h=round(width*ny/nx)
    img=Image.new("RGB",(1430,1098),"white")
    draw=ImageDraw.Draw(img)
    dark="#0e303b"
    _green="#19654a"
    def put(x,y,txt,size=18,color=dark,anchor="la"):
        draw.text((x,y),txt,fill=color,font=ImageFont.load_default(size),anchor=anchor)
    put(35,15,"Montezuma tidal wetland    /    Which ground connects to the slough?",33)
    put(36,65,"Inside the 2022 outline, most ground stays above the three levels or behind a barrier. Pixel width matters at the narrow cuts.",19)
    colors=["#e5e9e4","#cf842d","#046b85"]
    for j,(c,s) in enumerate(zip(colors,["Above water level","Low ground cut off","Path to inlet"])):
        x=35+j*247
        draw.rectangle((x,106,x+21,127),fill=c)
        put(x+30,105,s)
    put(810,106,"Cyan circle   Inlet          Red squares   Crossing test points",17)
    for j,v in enumerate((".5","1.0","1.5")):
        level=float(v)
        v=str(level)
        left=24+472*j
        top=184
        a=data[6]["curves"]["central"][int(round((level+.5)*10))]
        assert a["level"]==level
        put(left+8,146,f"+{level:.1f} m    /    {a['connected_m2']/ACRE:.1f} acres connected",23)
        pane=Image.new("RGB",(nx,ny),"white")
        for i,c in enumerate(colors):
            pane.paste(c,mask=Image.fromarray((base["base"]&(base[v]==i)).astype("uint8")*255))
        img.paste(pane.resize((width,h),Image.Resampling.BOX),(left,top))
        draw.rectangle((left,top,left+width,top+h),outline="#c3cbc9",width=1)
        x=left+width-44
        y=top+43
        draw.polygon([(x,y-19),(x-7,y),(x+7,y)],fill=dark)
        put(x,y+15,"N",16,dark,"mm")
        for k in ("inlet","road_inside","road_outside"):
            xx,yy=src["controls"][k]
            x=left+(xx-x0)*width/(6*nx)
            y=top+(y0-yy)*h/(6*ny)
            if k=="inlet":
                draw.ellipse((x-8,y-8,x+8,y+8),fill="#49edff",outline=dark,width=2)
            else:
                draw.rectangle((x-6,y-6,x+6,y+6),fill="#bb2244",outline="white",width=1)
        X=left+26
        Y=top+h-23
        draw.line((X,Y,X+500*width/(6*nx*USFT),Y),fill=dark,width=4)
        put(X,Y-28,"500 m",16)
    put(36,747,"Connected area depends on the path widths",25)
    put(36,794,"At +1.0 m the connected area ranges from about 21 to 42 acres",18)
    put(36,821,"across raster spacings and the narrow-cut test. At +1.5 m the",18)
    put(36,848,"range grows to 26 to 83 acres. No single curve passed.",18)
    put(36,897,"Colored maps use 6 ft pixels and four-way wet connections.",18)
    put(36,924,"The curve ranges include 4, 6 and 8 ft grids. A low crossing",18)
    put(36,951,"to the east could join another basin outside the outline.",18)
    leg=[("#046b85","Terrain"),("#99511d","Exclude narrow paths")]
    for i,(color,s) in enumerate(leg):
        xx=749+i*180
        draw.line((xx,761,xx+23,761),fill=color,width=5)
        put(xx+34,750,s,17)
    def pt(x,y):return (764+x*300,986-y*1.15)
    for v in (0,50,100,150):
        a,b=pt(0,v)
        draw.line((a,b,a+600,b),fill="#dae3e6")
        put(a-13,b,str(v),16,dark,"rm")
    for x in (0,.5,1,1.5,2):
        a,b=pt(x,0)
        put(a,b+18,f"{x:.1f} m",16,dark,"mm")
    for j,k in enumerate(("central","narrow")):
        for dx in (4,8,6):
            pts=[pt(e["level"],e["connected_m2"]/ACRE) for e in data[dx]["curves"][k] if e["level"]>=0]
            draw.line(pts,fill=leg[j][0],width=3 if dx==6 else 1)
    put(675,883,"acres",16)
    draw.line((35,1034,1394,1034),fill="#bfcccd")
    put(35,1049,"DWR 2025 Delta lidar, Zone 2   /   Heights in NAVD88   /   Open water is a mapped surface. Submerged depth and exchange are unknown.",17)
    img.save(HERE/"inlet-area.png")


if __name__=="__main__":study()
