import json,re,os,subprocess,time
W='/home/user/PrompTugal__News__Website'
SESS='https://claude.ai/code/session_016CrbJJcoCJnQM6GGY1xC5K'
def repo(pid): return 'PrompTugal__Agent__Place__'+'-'.join(w[:1].upper()+w[1:] for w in pid.split('-')).replace('-Do-','-do-').replace('-De-','-de-')
t=time.strftime('%Y-%m-%dT%H:%M:%SZ',time.gmtime())
def upd(pid,new,own=False):
    H='/home/user/'+repo(pid); f=f'{H}/data/by-place/{pid}.json'; j=json.load(open(f)); ln=j['latest_news']
    have={i['url'] for i in ln['items']}
    items=[i for i in ln['items']]+[i for i in new if i['url'] not in have]
    items.sort(key=lambda i:(i.get('published') or i.get('date') or ''),reverse=True)
    ln['items']=items[:40]; ln['read_at']=t
    pick=next((i for i in items if i.get('mentions_place') and i.get('date')),None) or next((i for i in items if i.get('date')),None)
    if own and new: pick=sorted(new,key=lambda i:i['published'],reverse=True)[0]
    ln['main_headline']={'title':pick['title'],'url':pick['url'],'source':pick['source'],'date':pick['date'],'read_at':pick['read_at'],'names_place':pick.get('mentions_place',False)} if pick else None
    j['updated']=t[:10]; j['by']=f'place.{pid}@PrompTugal.dinis'
    json.dump(j,open(f,'w'),indent=1,ensure_ascii=False); open(f,'a').write('\n')
    a=f'{H}/site/factory/dinis-cruz/account-f/agent.json'; g=json.load(open(a)); g['updated']=t[:16]+'Z'; g['signals']['news_read_at']=t; g['signals']['news_items']=len(ln['items']); g['signals']['main_headline_date']=pick['date'] if pick else None
    json.dump(g,open(a,'w'),indent=1,ensure_ascii=False); open(a,'a').write('\n')
    tr=f'Agent: cl-6.places@PrompTugal.dinis\nClaude-Session: {SESS}'
    subprocess.run(['git','add','data','site'],cwd=H); subprocess.run(['git','commit','-q','-m',f'Dated main headline for {pid}','-m',tr],cwd=H)
    subprocess.run(['git','pull','-q','--rebase','origin','dev'],cwd=H)
    p=subprocess.run(['git','push','-q','origin','dev'],cwd=H,capture_output=True,text=True); print(pid,len(new),'headline',pick['date'] if pick else None,'push',p.returncode,flush=True)
# Portugal: own signed articles
fp=json.load(open(f'{W}/desks/correspondent/front-page.json')); arts=[fp['lead']]+fp['top']; own=[]
for a in arts:
    s=a['article']; md=open(f'{W}/content/articles/{s}.md').read(); ti=re.search(r'^title:\s*"?(.*?)"?\s*$',md,re.M).group(1)
    own.append({'title':ti,'url':f'https://promptugal.news/articles/{s}.html','published':a['date'],'date':a['date'],'source':'PrompTugal.news (signed article)','source_site':'https://promptugal.news/','feed':'desks/correspondent/front-page.json','read_at':t,'mentions_place':True})
upd('portugal',own,own=True)
if os.path.exists('/home/user/tools/towns.json'):
    for pid,items in json.load(open('/home/user/tools/towns.json')).items():
        if items: upd(pid,items)

import os
if os.path.exists('/home/user/tools/councils.json'):
    for pid,items in json.load(open('/home/user/tools/councils.json')).items():
        if items: upd(pid,items)
