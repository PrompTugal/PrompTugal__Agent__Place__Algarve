import json,subprocess,time,unicodedata,html,urllib.parse,os
from xml.etree import ElementTree as ET
from email.utils import parsedate_to_datetime
W='/home/user/PrompTugal__News__Website'
names={'albufeira':'Albufeira','aljezur':'Aljezur','castro-marim':'Castro Marim','lagoa':'Lagoa','lagos':'Lagos','monchique':'Monchique','olhao':'Olhão','portimao':'Portimão','sao-bras-de-alportel':'São Brás','vila-do-bispo':'Vila do Bispo','alcoutim':'Alcoutim','vila-real-de-santo-antonio':'Vila Real de Santo António','silves':'Silves','tavira':'Tavira','castro-marim2':'Castro Marim'}
OUT=[('Barlavento','https://www.barlavento.pt/'),('Postal do Algarve','https://postal.pt/'),('A Voz do Algarve','https://www.avozdoalgarve.pt/')]
def norm(s): return unicodedata.normalize('NFKD',s).encode('ascii','ignore').decode().lower().replace('-',' ')
res={}
for pid,nm in names.items():
    if pid.endswith('2'): continue
    items=[]
    for src,base in OUT:
        time.sleep(1)
        r=subprocess.run(['curl','-sL','-m','25','-A','PrompTugal.news place-agent (https://promptugal.news/)','-w','\n%{http_code}',f'{base}?s={urllib.parse.quote(nm)}&feed=rss2'],capture_output=True)
        body,_,code=r.stdout.rpartition(b'\n'); at=time.strftime('%Y-%m-%dT%H:%M:%SZ',time.gmtime())
        if code.strip()!=b'200': continue
        try: root=ET.fromstring(body)
        except ET.ParseError: continue
        for it in root.iter('item'):
            t=html.unescape((it.findtext('title') or '').strip()); l=(it.findtext('link') or '').strip()
            if not t or not l or norm(nm) not in norm(t): continue
            try: d=parsedate_to_datetime(it.findtext('pubDate')).astimezone().strftime('%Y-%m-%dT%H:%MZ')
            except Exception: continue
            items.append({'title':t,'url':l,'published':d,'date':d[:10],'source':src,'source_site':base,'feed':f'{base}?s={nm}&feed=rss2','read_at':at,'mentions_place':True})
    items.sort(key=lambda i:i['published'],reverse=True); res[pid]=items[:10]; print(pid,len(items),flush=True)
json.dump(res,open('/home/user/tools/towns.json','w'),ensure_ascii=False,indent=1)
