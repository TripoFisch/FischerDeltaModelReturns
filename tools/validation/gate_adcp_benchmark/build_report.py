"""Build compact diagnostics and primary-source clock/catalog reconciliation."""
import json
import re
import xml.etree.ElementTree as ET
from collections import Counter
from datetime import UTC, datetime, timedelta, timezone
from html.parser import HTMLParser
from pathlib import Path


class Tables(HTMLParser):
    def __init__(self):
        super().__init__();self.rows=[];self.row=None;self.cell=None;self.inside=0
    def handle_starttag(self,tag,attrs):
        if tag=='table':self.inside+=1
        if self.inside and tag=='tr':self.row=[]
        if self.inside and tag in ('td','th'):self.cell=[]
    def handle_data(self,data):
        if self.cell is not None:self.cell.append(data)
    def handle_endtag(self,tag):
        if tag in ('td','th') and self.cell is not None:
            self.row.append(' '.join(''.join(self.cell).split()));self.cell=None
        if tag=='tr' and self.row is not None:
            self.rows.append(self.row);self.row=None
        if tag=='table':self.inside-=1


def table_rows(path):
    t=Tables();t.feed(path.read_text(encoding='utf8'))
    rows=[]
    for row in t.rows:
        if row and re.fullmatch(r'\d+/\d+/\d+',row[0]):
            start=datetime.strptime(row[0]+' '+row[1],'%m/%d/%y %H:%M')
            end=datetime.strptime(row[0]+' '+row[2],'%m/%d/%y %H:%M')
            if end<start:end+=timedelta(days=1)
            rows.append({'start_pst':start.isoformat(),'end_pst':end.isoformat(),
                         'published_water_flux_m3_s':float(row[4].replace('−','-').replace(' ','').replace(',',''))})
    return rows


def run(base):
    summary=json.loads((base/'parsed-summary.json').read_text())
    campaign_tables={k:table_rows(base/'sources'/f'paper-table{v}.html') for k,v in
                     [('2016_March.zip',5),('2016_June.zip',6),('2017_February.zip',7)]}
    clock_rows=[]
    for row in summary['files']:
        first=datetime.fromisoformat(row['start_raw_clock']);last=datetime.fromisoformat(row['end_raw_clock'])
        nearest=min(campaign_tables[row['archive']],key=lambda r:abs((datetime.fromisoformat(r['start_pst'])-first).total_seconds()))
        ds=(first-datetime.fromisoformat(nearest['start_pst'])).total_seconds()
        de=(last-datetime.fromisoformat(nearest['end_pst'])).total_seconds()
        match=abs(ds)<=60 and abs(de)<=60
        clock_rows.append({'member':row['member'],'paper_table_match':match,'start_difference_s':ds,'end_difference_s':de,
                           'start_raw_clock':row['start_raw_clock'],'end_raw_clock':row['end_raw_clock'],
                           'nearest_published':nearest,
                           'start_utc':first.replace(tzinfo=timezone(timedelta(hours=-8))).astimezone(UTC).isoformat() if match else None,
                           'end_utc':last.replace(tzinfo=timezone(timedelta(hours=-8))).astimezone(UTC).isoformat() if match else None,
                           'status':'primary-table fixed PST verified' if match else 'not matched to paper; raw clock retained'})
    clock_result={'source':'https://link.springer.com/article/10.1007/s12237-021-00929-y',
                  'tables':campaign_tables,'method':'Compare raw first/last clocks with primary appendix start/end minutes; both endpoints within60s. No fitted offset. Primary captions and column headers explicitly PST for all three campaigns. Fixed offset UTC-08:00; never daylight-saving local time.',
                  'matched_files':sum(r['paper_table_match'] for r in clock_rows),'rows':clock_rows}
    (base/'clock-reconciliation.json').write_text(json.dumps(clock_result,indent=2)+'\n')
    campaigns=[]
    for name,published in campaign_tables.items():
        files=[r for r in summary['files'] if r['archive']==name]
        counts=Counter();refs=Counter();avg=Counter();pg=Counter()
        for row in files:
            counts.update(row['counts']);refs.update(row['references']);avg.update(row['averaging_counts']);pg.update(row['percent_good_histogram'])
        campaigns.append({'archive':name,'files':len(files),'paper_files':len(published),'counts':dict(counts),
                          'references':dict(refs),'averaging_counts':dict(avg),'percent_good_histogram':dict(pg),
                          'exported_cell_depth_min_m':min(r['stats']['exported_cell_depth_m']['min'] for r in files),
                          'exported_cell_depth_max_m':max(r['stats']['exported_cell_depth_m']['max'] for r in files)})
    catalogs=[]
    for month,dates in [('201603',['20160321','20160322']),('201606',['20160623']),('201702',['20170227','20170228'])]:
        root=ET.parse(base/'historical'/f'ncei-{month}.xml').getroot()
        rows=[]
        for element in root.iter():
            name=element.get('name','');path=element.get('urlPath')
            if path and any(d in name for d in dates):
                rows.append({'name':name,'url_path':path,'bytes_approx':next((float(c.text)*1e6 for c in element if c.tag.endswith('dataSize')),None)})
        catalogs.append({'month':month,'dates':dates,'files':rows,'field_file_count':sum('.fields.' in r['name'] for r in rows),'station_file_count':sum('.stations.' in r['name'] for r in rows)})
    (base/'historical-inventory.json').write_text(json.dumps({'catalogs':catalogs},indent=2)+'\n')
    clock_audit=json.loads((base/'raw-clock-audit.json').read_text())
    snapshot=json.loads((base/'snapshot-results.json').read_text())
    for campaign in campaigns:
        audit_rows=[r for r in clock_audit['files'] if r['member'].startswith(campaign['archive'][:-4]+'/')]
        campaign['duplicate_clock_records']=sum(r['duplicate_clock_records'] for r in audit_rows)
        campaign['elapsed_time_reversals']=sum(sum(v for k,v in r['elapsed_step_seconds_histogram'].items() if float(k)<0) for r in audit_rows)
    result={'campaigns':campaigns,'files':len(summary['files']),'parse_failures':summary['failures'],
            'paper_clock_matches':clock_result['matched_files'],'all_files_retained':True,
            'strict_matched_model_scored_pairs':0,'conditional_snapshot_scored_pairs':snapshot['panels']['all_finite_measured']['all_depths']['pairs'],
            'cross_file_exact_duplicate_counts':clock_audit['cross_file_exact_duplicate_counts'],'forecast_gain_claimed':False,
            'june_unmatched':[r['member'] for r in clock_rows if '2016_June/' in r['member'] and not r['paper_table_match']]}
    (base/'results.json').write_text(json.dumps(result,indent=2)+'\n')
    print(json.dumps(result,indent=2))


if __name__=='__main__':run(Path(__file__).with_name('evidence'))
