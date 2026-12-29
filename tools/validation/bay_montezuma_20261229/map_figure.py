"""Draw a laboratory figure from classified polygons and the two prior study layouts."""
import json

from PIL import Image, ImageDraw, ImageFont
from map_survey import HERE, load_footprint, source, parts


def main():
    island,at,utm=load_footprint()
    metadata,groups=source(island)
    survey=json.loads((HERE/"map-survey.json").read_bytes())
    positions=json.loads((HERE/"map-comparison.json").read_bytes())
    assert metadata==survey["receipt"] and len(positions)==3
    scale=2.7
    x0,y0,x1,y1=island.buffer(200).bounds
    def point(x,y):
        return 18+(x-x0)/scale,118+(y1-y)/scale
    def line(path):
        return [point(x,y) for x,y in path]
    img=Image.new("RGB",(1340,1070),"white")
    draw=ImageDraw.Draw(img)
    ink="#0a2d36"
    grey="#354f5a"
    def label(x,y,t,size=18,color=ink,anchor="la"):
        draw.text((x,y),t,font=ImageFont.load_default(size),fill=color,anchor=anchor)
    colors=dict(grassland="#d5ba8a",leveed="#aa9577",emergent="#abd381",other="#71966a",
                slough="#154575",open="#66b0dd",ditch="#015f7a",mud="#f3d2b8")
    for k,g in groups.items():
        mask=Image.new("L",img.size,0)
        shape=ImageDraw.Draw(mask)
        for region in parts(g):
            if region.area<=0:continue
            shape.polygon(line(region.exterior.coords),fill=255)
            for h in region.interiors:
                shape.polygon(line(h.coords),fill=0)
        img.paste(colors[k],mask=mask)
    draw.line(line(island.exterior.coords),fill="white",width=4)
    draw.line(line(island.exterior.coords),fill="#453932",width=2)
    def symbol(x,y,key):
        c="#ffd600" if key=="rim" else "#a90166"
        if key=="rim":draw.ellipse((x-10,y-10,x+10,y+10),outline=ink,fill=c,width=2)
        else: draw.polygon([(x,y-12),(x+11,y),(x,y+12),(x-11,y)],outline="#ffffff",fill=c,width=2)
    for key,row in survey["spots"].items():
        for p in row:
            symbol(*point(p["x"],p["y"]),key)
    for n,r in enumerate(positions):
        a=r["ref"]
        x,y=point(a["x"],a["y"])
        draw.ellipse((x-15,y-15,x+15,y+15),fill=ink,outline="white",width=2)
        label(x,y,chr(65+n),19,"white","mm")
    # Visual anchors use the projected geometry, not study results.
    label(28,16,"Bradmoor Island    /    Suisun Marsh",37)
    label(29,68,"Five openings were built. Which ones can we locate from the air?",24,grey)
    draw.rectangle((968,116,1320,970),fill="#eef4f5")
    label(990,135,"Two simulated layouts",23)
    for i,(key,t) in enumerate([("rim","Rim trial"),("north","North trial")]):
        symbol(1004,199+i*40,key)
        label(1032,188+i*40,t,19)
    draw.line((995,274,1016,274),width=2,fill="#453932")
    label(1032,263,"Earlier island outline",19)
    label(990,325,"2024 aerial survey",23)
    for n,(key,t) in enumerate([("slough","Outer sloughs"),("open","Tidal open water"),("ditch","Tidal ditches"),("mud","Tidal mudflat"),("emergent","Tules and cattails"),("other","Other tidal cover"),("leveed","Mapped as non-tidal")]):
        y=376+35*n
        draw.rectangle((995,y,1016,y+18),fill=colors[key])
        label(1032,y-1,t,18)
    label(990,665,"Possible water paths",23)
    for i,t in enumerate(["A    Northwest via mudflat","B    Northeast via ditch","C    Southwest via mudflat"]):
        label(993,720+35*i,t,19)
    for i,t in enumerate(["The survey alone cannot locate","all five openings or establish","how deep the channels are."]):
        label(993,848+i*28,t,19,grey)
    x,y=72,164
    label(x,y-24,"N",18,ink,"mm")
    draw.polygon([(x,y-10),(x-8,y+16),(x,y+8),(x+8,y+16)],fill=ink)
    x,y=712,930
    draw.line((x,y,x+500/scale,y),fill=ink,width=4)
    for dx in (0,500/scale):
        draw.line((x+dx,y-7,x+dx,y+7),fill=ink,width=3)
    label(x+250/scale,y+10,"500 m",17,ink,"ma")
    label(28,1005,"Source    California Department of Fish and Wildlife, VegCAMP ds3221, June 2024 aerial survey, CC BY 4.0.",17,grey)
    label(28,1032,"Study changes    Projected and simplified polygons, combined habitat classes, prior trial points and inferred paths.",17,grey)
    img.save(HERE/"bradmoor-2024.png")


if __name__=="__main__":
    main()
