"""Fetch and verify only the NOAA source tables for the previously retrieved tiles."""
from pathlib import Path
import json
import sqlite3
import sys
from xml.etree import ElementTree

from atlas import SCHEME,download


def read_table(path):
    blob=path.read_bytes()
    if b"<!ENTITY" in blob or b"<!DOCTYPE" in blob:
        raise ValueError("Unsupported table")
    root=ElementTree.fromstring(blob)
    rat=root.find(".//GDALRasterAttributeTable")
    names=[field.findtext("Name").lower() for field in rat.findall("FieldDefn")]
    result={}
    for row in rat.findall("Row"):
        entry=dict(zip(names,[p.text for p in row.findall("F")],strict=True))
        result[int(float(entry["value"]))]=entry
    return result


def fetch(folder):
    manifest=json.loads((folder/"atlas.json").read_bytes())
    catalog=folder/(SCHEME+".gpkg")
    provenance={}
    with sqlite3.connect(catalog.resolve().as_uri()+"?mode=ro&immutable=1",uri=True) as db:
        for key,tile in manifest["tiles"].items():
            (url,digest),=db.execute(f"SELECT RAT_Link,RAT_SHA256_Checksum FROM {SCHEME} WHERE Tile=?",(key,))
            assert url==tile["table"] and url.endswith(".tiff.aux.xml")
            dest=folder/(key+".xml")
            provenance[key]=download(url,dest,2000000,digest.lower())
            rows=read_table(dest)
            print(key,len(rows),list(next(iter(rows.values()))),flush=True)
    with (folder/"tables.json").open("x") as fp:
        json.dump(provenance,fp,indent=2)
        fp.write("\n")


if __name__=="__main__":
    fetch(Path(sys.argv[1]))
