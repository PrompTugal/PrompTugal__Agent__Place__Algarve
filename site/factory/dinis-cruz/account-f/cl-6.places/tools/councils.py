import json,re,subprocess,time,html
from datetime import datetime,timezone,timedelta
SITES={'lagoa':('Câmara Municipal de Lagoa','https://www.cm-lagoa.pt/'),'lagos':('Câmara Municipal de Lagos','https://www.cm-lagos.pt/municipio/noticias'),
'albufeira':('Município de Albufeira','https://www.cm-albufeira.pt/'),'portimao':('Câmara Municipal de Portimão','https://www.cm-portimao.pt/'),
'vila-do-bispo':('Câmara Municipal de Vila do Bispo','https://www.cm-viladobispo.pt/'),'porto':('Câmara Municipal do Porto','https://www.cm-porto.pt/')}
UA='PrompTugal.news place-agent (https://promptugal.news/)'
def get(u):
    time.sleep(1)
    r=subprocess.run(['curl','-sL','-m','25','-A',UA,'-w','\n%{http_code}',u],capture_output=True)
    b,_,c=r.stdout.rpartition(b'\n'); return b.decode('utf-8','replace'),c.decode().strip()
def date_of(page):
    for pat in (r'article:published_time"\s+content="([^"]+)"',r'itemprop="datePublished"[^>]*content="([^"]+)"',r'<time[^>]+datetime="([^"]+)"',r'"datePublished"\s*:\s*"([^"]+)"'):
        m=re.search(pat,page)
        if m:
            try: return datetime.fromisoformat(m.group(1).replace('Z','+00:00')).date().isoformat()
            except Exception: pass
    return None
out={}; cutoff=(datetime.now(timezone.utc)-timedelta(days=21)).date().isoformat()
for pid,(name,url) in SITES.items():
    pg,c=get(url); at=time.strftime('%Y-%m-%dT%H:%M:%SZ',time.gmtime()); items=[]
    if c!='200': out[pid]=[]; continue
    seen=set()
    for h,x in re.findall(r'<a[^>]+href="([^"]+)"[^>]*>(.*?)</a>',pg,re.S):
        t=html.unescape(re.sub(r'<[^>]+>','',x)); t=re.sub(r'\s+',' ',t).strip()
        if len(t)<30 or not re.search(r'notic|/20\d\d|aviso|edital',h,re.I): continue
        u=h if h.startswith('http') else url.split('/',3)[0]+'//'+url.split('/')[2]+(h if h.startswith('/') else '/'+h)
        if u in seen: continue
        seen.add(u)
        if len(seen)>10: break
        ap,ac=get(u); d=date_of(ap) if ac=='200' else None
        if d and d>=cutoff:
            items.append({'title':t,'url':u,'published':d,'date':d,'source':name+' (official site)','source_site':url,'feed':url,'read_at':time.strftime('%Y-%m-%dT%H:%M:%SZ',time.gmtime()),'mentions_place':True})
    items.sort(key=lambda i:i['date'],reverse=True); out[pid]=items[:8]; print(pid,len(seen),len(items),flush=True)
json.dump(out,open('/home/user/tools/councils.json','w'),ensure_ascii=False,indent=1)
