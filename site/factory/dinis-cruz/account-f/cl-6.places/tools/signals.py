#!/usr/bin/env python3
"""signals.py [pid...]: write data/by-place/now/<pid>.json and data/by-place/<pid>.json in each home; update area; commit and push."""
import json,os,sys,subprocess,shutil
W='/home/user/PrompTugal__News__Website'; LN='/tmp/claude-0/-home-user-PrompTugal--Agent--Place--Algarve/631f3969-8748-5bde-9445-c48b1e9fd1e5/scratchpad/ln/data/by-place/now'
SESS='https://claude.ai/code/session_016CrbJJcoCJnQM6GGY1xC5K'
places={p['id']:p for p in json.load(open(f'{W}/data/by-place/places.json'))['places'] if p['id'] not in ('london','loule','faro','lisboa')}  # London is cl-6.place.london's alone
news=json.load(open('/home/user/tools/news.json')); st=json.load(open('/home/user/tools/state.json'))
def now(): return subprocess.run(['date','-u','+%Y-%m-%dT%H:%MZ'],capture_output=True,text=True).stdout.strip()
def repo(pid): return 'PrompTugal__Agent__Place__'+'-'.join(w[:1].upper()+w[1:] for w in pid.split('-')).replace('-Do-','-do-').replace('-De-','-de-')
def sh(cwd,*a): return subprocess.run(a,cwd=cwd,capture_output=True,text=True)
for pid in (sys.argv[1:] or list(places)):
    H='/home/user/'+repo(pid); t=now(); os.makedirs(f'{H}/data/by-place/now',exist_ok=True)
    live=os.path.exists(f'{LN}/{pid}.json')
    nf=f'{H}/data/by-place/now/{pid}.json'
    rd=json.load(open(nf))['read_at'] if os.path.exists(nf) else None   # now/*.json is outside my grant: not rewritten
    src=f'{W}/data/by-place/{pid}.json'
    base=json.load(open(src)) if os.path.exists(src) else {'id':pid,'name':places[pid]['name'],'kind':places[pid]['kind'],'parent':places[pid]['parent'],'status':'live'}
    items=sorted(news.get(pid,[]),key=lambda i:(i.get('published') or ''),reverse=True)
    items=items[:30]
    for i in items: i['date']=(i['published'] or '')[:10] or None
    pick=next((i for i in items if i['mentions_place'] and i['date']),None) or next((i for i in items if i['date']),None)
    main={'title':pick['title'],'url':pick['url'],'source':pick['source'],'date':pick['date'],'read_at':pick['read_at'],'names_place':pick['mentions_place']} if pick else None
    base['latest_news']={'read_at':t,'by':f'place.{pid}@PrompTugal.dinis (run by cl-6.places@PrompTugal.dinis)',
      'about':'Headlines read from the place\'s local outlets\' public feeds: headline, link, source and time read only; nothing is copied from the articles. The sources\' licences are not cleared by rights@, so these are leads with links, not for republication. Items with mentions_place true name the place in the headline.',
      'main_headline':main,'items':items}
    base['updated']=t[:10]; base['by']=f'place.{pid}@PrompTugal.dinis'
    json.dump(base,open(f'{H}/data/by-place/{pid}.json','w'),indent=1,ensure_ascii=False); open(f'{H}/data/by-place/{pid}.json','a').write('\n')
    # area
    ad=f'{H}/site/factory/dinis-cruz/account-f'; a=json.load(open(f'{ad}/agent.json'))
    a['state']='history and area done; local signals and news read'+('' if live else ' (news only: no live signals feed for this place)'); a['updated']=t
    a['signals']={'read_at':rd,'now_files':'not refreshed: data/by-place/now/*.json is outside my ABP grant (P11)','news_read_at':t,'news_items':len(items),'ipma':'withheld: non-commercial use only; linked, not copied (Dinis, 18 Nov 2026)','airport':'adsb.lol (ODbL)' if live and pid in('faro','algarve') else None}
    json.dump(a,open(f'{ad}/agent.json','w'),indent=1,ensure_ascii=False); open(f'{ad}/agent.json','a').write('\n')
    s=open(f'{ad}/now.md').read().split('\n- Next:')[0]
    s=s.split('\n- State:')[0]+f"\n- State: {a['state']}.\n- History: done. Area: done.\n- Signals: {'read at '+rd if rd else 'none (no live feed)'}; news: {len(items)} headlines read at {t}, in `data/by-place/{pid}.json` (`latest_news`).\n- IPMA: linked, never copied (non-commercial use only).\n- Next: the next wake re-reads signals and news; council notices and transport pages are not yet read (council sites refused or were unreachable from this container).\n"
    s=s.replace(s.split('\n')[2],f'Updated {t}.',1) if False else s
    open(f'{ad}/now.md','w').write(s)
    tr=f"Agent: cl-6.places@PrompTugal.dinis\nClaude-Session: {SESS}"
    sh(H,'git','add','data','site')
    r=sh(H,'git','commit','-q','-m',f'Local signals and news read for {places[pid]["name"]}','-m',tr)
    sh(H,'git','pull','-q','--rebase','origin','dev')
    p=sh(H,'git','push','-q','origin','dev')
    st.setdefault(pid,{})['signals']=rd or t; st[pid]['news']=len(items)
    print(pid,'live' if live else 'news-only',len(items),'push',p.returncode,p.stderr.strip()[:80],flush=True)
json.dump(st,open('/home/user/tools/state.json','w'))
