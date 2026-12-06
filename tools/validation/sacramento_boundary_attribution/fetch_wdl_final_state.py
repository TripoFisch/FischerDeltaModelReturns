"""Follow the public WDL station form; retain every response and declaration."""
from datetime import datetime, timezone
from html.parser import HTMLParser
import hashlib
import http.cookiejar
import json
from pathlib import Path
import re
import sys
from urllib.parse import urlencode
from urllib.request import build_opener, HTTPCookieProcessor, Request

URL='https://wdl.water.ca.gov/WaterDataLibrary/StationDetails.aspx?Station=A02939Q&source=map'
PREFIX='wt98$OutSystemsUIWeb_wt23$block$wtContent$wtMainContent$'

class Form(HTMLParser):
    def __init__(self):
        super().__init__();self.fields={};self.select=None
    def handle_starttag(self,tag,attrs):
        a=dict(attrs)
        if tag=='input' and 'name' in a and a.get('type') not in ('submit','button','checkbox','radio') and 'disabled' not in a:
            self.fields[a['name']]=a.get('value','')
        if tag=='select':self.select=a.get('name')
        if tag=='option' and self.select and ('selected' in a or self.select not in self.fields):self.fields[self.select]=a.get('value','')
    def handle_endtag(self,tag):
        if tag=='select':self.select=None

def main(root):
    root=Path(root);out=root/'wdl-probe-final-state';out.mkdir()
    plan=Path(__file__).with_name('wdl-protocol.json')
    (out/'declaration.json').write_text(json.dumps({'started_utc':datetime.now(timezone.utc).isoformat(),'protocol_sha256':hashlib.sha256(plan.read_bytes()).hexdigest(),'code_sha256':hashlib.sha256(Path(__file__).read_bytes()).hexdigest()},indent=2))
    opener=build_opener(HTTPCookieProcessor(http.cookiejar.CookieJar()));manifest=[]
    def get(name,url,data=None):
        entry={'name':name,'url':url,'method':'POST' if data else 'GET','at_utc':datetime.now(timezone.utc).isoformat()}
        raw=b''
        if data:
            (out/(name+'-request.txt')).write_bytes(data);entry['request_sha256']=hashlib.sha256(data).hexdigest()
        try:
            with opener.open(Request(url,data=data,headers={'User-Agent':'FDMR-public-boundary-attribution/1'}),timeout=45) as r:
                raw=r.read(7900001);entry.update(status=r.status,content_type=r.headers.get('Content-Type'),content_disposition=r.headers.get('Content-Disposition'))
                if len(raw)>7900000:entry['error']='Capped partial response'
        except Exception as e:entry['error']=str(e)
        if raw:
            p=out/(name+'.html');p.write_bytes(raw);entry.update(path=p.name,bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
        manifest.append(entry);(out/'manifest.json').write_text(json.dumps(manifest,indent=2)+'\n');print(json.dumps(entry),flush=True)
        return raw.decode('utf-8','replace')
    # Quality codes retained in the first request batch.
    s=get('station',URL);f=Form();f.feed(s)
    states=re.findall(r"input\[name=__OSVSTATE\].{0,15}val\('([^']+)'\)",s)
    if len(states)!=1:raise ValueError('Expected exact client final-state setter')
    f.fields['__OSVSTATE']=states[0]
    # This exact public row is the Raw Point Data subordinate to Stream Flow Rate.
    if 'wtTraceTable_ctl06_wt200' not in s or 'Stream Flow Rate' not in s:raise ValueError('Station form changed')
    f.fields.update(__EVENTTARGET=PREFIX+'wtTraceTable$ctl06$wt200',__EVENTARGUMENT='Click')
    get('select-flow-raw',URL,urlencode(f.fields).encode())

if __name__=='__main__':main(sys.argv[1])
