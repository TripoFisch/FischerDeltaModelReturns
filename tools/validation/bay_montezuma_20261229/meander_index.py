"""Read-only index for locating geometric and measurement support in Wark (1993)."""
import os
from pathlib import Path
import re
import sys

import pypdf
from marsh import MC,sha

LINK="https://theses.gla.ac.uk/75709/1/13818426.pdf"
DIGEST="a7fc7e7cd7ff3fcd76f16193bdc86a4884175153830feb6503b149470a2fecf0"
SOURCE=Path(os.environ["RESEARCH"])/"build/compound-flume/wark.bin"
WORK=MC/"wark-pages"


def fragments(p,doc):
    f=WORK/str(p)
    if not f.exists():
        f.write_text(doc.pages[p-1].extract_text())
    return f.read_text()


def scan(first,last):
    WORK.mkdir(exist_ok=True)
    assert sha(SOURCE)==DIGEST
    pdf=pypdf.PdfReader(SOURCE)
    assert len(pdf.pages)==558
    for p in range(first,last+1):
        content=fragments(p,pdf)
        words=" ".join(content.split())
        hits=re.findall(r".{0,25}(?:Vicksburg|FCF|SDB2|SDKI|Kiely|SDVB|Phase B|meander(?:ing|s)?).{0,27}",words,re.I)
        if not hits and not 495<=p<=517:continue
        print(p,len(content),len(hits),str(hits[:2])[:126])


if __name__=="__main__":
    scan(int(sys.argv[1]),int(sys.argv[2]))
