#!/usr/bin/env python3
"""news.py: read each outlet feed once (headline, link, date only), write /home/user/tools/news.json {pid: [items]}."""
import json,os,re,subprocess,time,unicodedata,html,sys
from xml.etree import ElementTree as ET
from email.utils import parsedate_to_datetime
W='/home/user/PrompTugal__News__Website'
places={p['id']:p for p in json.load(open(f'{W}/data/by-place/places.json'))['places'] if p['id'] not in ('london','loule','faro','lisboa')}
mbp=json.load(open(f'{W}/data/media/by-place.json'))
KEY={'lisboa':'place:lisbon'}
def norm(s): return unicodedata.normalize('NFKD',s).encode('ascii','ignore').decode().lower()
def outlets_for(pid):
    k=KEY.get(pid,'place:'+pid)
    o=mbp['places'].get(k)
    if o: return o,False
    reg=mbp['places'].get('place:algarve',[]) if places[pid]['parent'] in ('algarve',) else mbp['places'].get('place:portugal',[])
    return reg,True   # inherited, filter by mention
cache={}
def now(): return time.strftime('%Y-%m-%dT%H:%M:%SZ',time.gmtime())
def fetch(slug):
    if slug in cache: return cache[slug]
    f=f'{W}/assets/media/feeds/{slug}.json'
    if not os.path.exists(f): cache[slug]=None; return None
    url=json.load(open(f)).get('feed')
    time.sleep(1)
    r=subprocess.run(['curl','-sL','-m','25','-A','PrompTugal.news place-agent (https://promptugal.news/)','-w','\n%{http_code}',url],capture_output=True)
    body,_,code=r.stdout.rpartition(b'\n'); at=now(); items=[]
    if code.strip()==b'200':
        try:
            root=ET.fromstring(body)
            for it in root.iter('item'):
                t=(it.findtext('title') or '').strip(); l=(it.findtext('link') or '').strip(); d=it.findtext('pubDate') or ''
                try: d=parsedate_to_datetime(d).astimezone().strftime('%Y-%m-%dT%H:%MZ') if d else None
                except Exception: d=None
                if t and l: items.append({'title':html.unescape(t),'url':l,'published':d})
        except ET.ParseError: pass
    cache[slug]={'url':url,'read_at':at,'status':code.decode().strip(),'items':items[:25]}
    print(slug,code.decode().strip(),len(items),flush=True)
    return cache[slug]
out={}
for pid,p in places.items():
    outs,inherited=outlets_for(pid); name=norm(p['name'].replace('The ','')); res=[]
    for o in outs:
        slug=o['org'].split(':',1)[1]; fd=fetch(slug)
        if not fd or not fd['items']: continue
        its=fd['items']
        if inherited or pid in ('algarve','portugal'):
            its=[i for i in its if name in norm(i['title'])] if not pid in ('algarve','portugal') else its[:6]
        else: its=its[:6]
        for i in its[:6]:
            res.append({**i,'source':o['name'],'source_site':o['website'],'feed':fd['url'],'read_at':fd['read_at'],'mentions_place':name in norm(i['title'])})
    out[pid]=res
json.dump(out,open('/home/user/tools/news.json','w'),ensure_ascii=False,indent=1)
print({k:len(v) for k,v in out.items()})
