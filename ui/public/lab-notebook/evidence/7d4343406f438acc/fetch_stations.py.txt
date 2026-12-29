import datetime as dt, pathlib,os,urllib.request,urllib.parse,time
out = pathlib.Path(os.environ['MC'])
for start,hours in [(dt.datetime(2026,8,19),336),(dt.datetime(2026,9,3),336),(dt.datetime(2026,10,3),336),(dt.datetime(2026,10,18),336),(dt.datetime(2026,11,2),336),(dt.datetime(2026,11,19,4),332)]:
    end = start + dt.timedelta(hours=hours)
    for site,sensors in [('NSL','20,21,1'),('MSL','1'),('CSE','1')]:
        file=out/(start.strftime('%m%d')+'-'+site+'.csv')
        if file.exists(): continue
        q={'Stations':site,'SensorNums':sensors,'dur_code':'E','Start':start.strftime('%Y-%m-%dT%H:%M'),'End':end.strftime('%Y-%m-%dT%H:%M')}
        u='https://cdec.water.ca.gov/dynamicapp/req/CSVDataServlet?'+urllib.parse.urlencode(q)
        try:
            with urllib.request.urlopen(urllib.request.Request(u,headers={'User-Agent':'Sturgeon/2.1.3 research (tripofisch.com)'}),timeout=15) as r: data=r.read(2_000_000)
            if not data.startswith(b'STATION_ID') or len(data)==2_000_000:
                print('No CSV',site,len(data),data[:80])
                break
            print(file.name,len(data),data.splitlines()[0],len(data.splitlines()))
            file.write_bytes(data)
        except OSError as e: print(site,e)
        time.sleep(1)
