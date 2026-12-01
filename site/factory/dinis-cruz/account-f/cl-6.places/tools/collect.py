#!/usr/bin/env python3
"""collect.py <place_id> <home_dir>: copy one place's entire history into <home>/history/."""
import sys, os, re, json, subprocess, pickle, shutil, hashlib
SRC='/home/user/src'; W='/home/user/PrompTugal__News__Website'
REPOS={'PrompTugal__News__Website':W,'PrompTugal__News__Data':f'{SRC}/PrompTugal__News__Data','PrompTugal__Agent__Conductor':f'{SRC}/PrompTugal__Agent__Conductor'}
CACHE='/home/user/tools/index.pkl'
def sh(cwd,*a,inp=None):
    return subprocess.run(a,cwd=cwd,capture_output=True,check=True,input=inp).stdout
def build_index():
    idx={}
    for name,d in REPOS.items():
        out=sh(d,'git','log','--no-renames','--name-only','--format=%x01%H|%aI|%an|%s').decode('utf-8','replace')
        commits=[];cur=None
        for line in out.split('\n'):
            if line.startswith('\x01'):
                h,dt,an,s=line[1:].split('|',3); cur={'h':h,'d':dt,'a':an,'s':s,'p':[]}; commits.append(cur)
            elif line.strip() and cur is not None: cur['p'].append(line)
        idx[name]=commits
    pickle.dump(idx,open(CACHE,'wb')); return idx
idx=pickle.load(open(CACHE,'rb')) if os.path.exists(CACHE) else build_index()
places={p['id']:p for p in json.load(open(f'{W}/data/by-place/places.json'))['places']}
def pred(pid,repo):
    name=places[pid]['name']; pn=re.escape(pid)
    rx_agent=re.compile(r'(^|/)(place|site)\.'+pn+r'(?![A-Za-z0-9-])')
    rx_districts=re.compile(r'(^|/)place\.districts(?![A-Za-z0-9-])') if pid=='portugal' else None
    rx_data=re.compile(r'^data/(by-place|events/by-place|social/by-place)/(now/)?'+pn+r'\.json(\.sig)?$|^data/places/'+pn+r'/|^discovery/(by-place|claims/by-place)/'+pn+r'(/|\.json)')
    rx_desk=re.compile(r'^desks/.*(^|[/_.-])'+pn+r'([._/-]|$)')
    def f(p):
        if repo=='PrompTugal__News__Website':
            if rx_agent.search(p) or (rx_districts and rx_districts.search(p)) or rx_data.search(p): return True
            if pid!='portugal' and rx_desk.search(p):
                longer=[q for q in places if q!=pid and q.startswith(pid+'-')]
                if any(re.search(r'[/_.-]'+re.escape(q)+r'([._/-]|$)',p) for q in longer): return False
                return True
            return False
        if repo=='PrompTugal__News__Data': return bool(rx_data.search(p))
        return False
    return f
SHARED=[('PrompTugal__News__Website',p) for p in ['board/the-account-move.md','board/briefs/2026-11-15-the-place-agents.md','board/guidance/2026-11-14-promptugal-by-place.md','board/guidance/2026-11-16-the-home-page-is-the-places-and-the-districts.md','board/guidance/2026-11-16-live-local-signals-and-what-is-local.md','board/team/conductor/place-agents.json','data/by-place/places.json']]+[('PrompTugal__Agent__Conductor','history/board/briefs/2026-11-16-home-page-by-place.md')]
def blank(path,data):
    if 'board/inboxes/' in path and path.endswith('.json'):
        try:
            d=json.loads(data)
            for k in ('append_token','sealed'):
                if k in d: d[k]=''
            return (json.dumps(d,indent=1,ensure_ascii=False)+'\n').encode()
        except Exception: pass
    return data
def dest(repo,p,home):
    return os.path.join(home,'history',p) if repo=='PrompTugal__News__Website' else os.path.join(home,'history','other-repos',repo,p)
def main(pid,home):
    TS=subprocess.run(["date","-u","+%Y-%m-%dT%H:%MZ"],capture_output=True,text=True).stdout.strip()
    d=os.path.join(home,'history'); shutil.rmtree(d,ignore_errors=True); os.makedirs(d)
    prov=[];log=[];nfiles=0
    for repo,rd in REPOS.items():
        f=pred(pid,repo); last={}; touched=[]
        for c in idx[repo]:
            hit=[p for p in c['p'] if f(p)]
            if hit:
                touched.append((c,hit))
                for p in hit: last.setdefault(p,c)   # commits are newest first
        for c,hit in touched:
            log.append((c['d'],repo,c,hit))
        paths=set(last)|{p for r,p in SHARED if r==repo}
        for p in sorted(paths):
            c=last.get(p) or next((c for c in idx[repo] if p in c['p']),None)
            try: data=sh(rd,'git','show',f'HEAD:{p}'); ref='HEAD'
            except subprocess.CalledProcessError:
                try: data=sh(rd,'git','show',f'{c["h"]}^:{p}'); ref='last version before it was deleted'
                except subprocess.CalledProcessError: continue
            data=blank(p,data)
            out=dest(repo,p,home); os.makedirs(os.path.dirname(out),exist_ok=True); open(out,'wb').write(data)
            nfiles+=1
            shared=any(r==repo and q==p for r,q in SHARED) and p not in last
            prov.append((repo,p,c,ref,shared))
    # guidance rows
    rows=[]
    try:
        readme=open(f'{W}/board/guidance/README.md',encoding='utf-8').read().split('\n')
        nm=places[pid]['name']; key=[f'place.{pid}']
        if pid!='portugal': key+= [nm,nm.replace('The ','')]
        gen=re.compile(r'by place|home page is the places|Live local signals|district capital|place agent',re.I)
        for i,l in enumerate(readme,1):
            if l.startswith('|') and (any(k in l for k in key) or gen.search(l)): rows.append((i,l))
    except Exception: pass
    gd=os.path.join(d,'board/guidance'); os.makedirs(gd,exist_ok=True)
    with open(os.path.join(gd,'README-rows.md'),'w') as g:
        g.write(f"# Guidance rows for {places[pid]['name']}\n\nRows of `board/guidance/README.md` in PrompTugal__News__Website (read {TS}) that name this place or the by-place programme. Source: https://github.com/PrompTugal/PrompTugal__News__Website/blob/dev/board/guidance/README.md\n\n")
        for i,l in rows: g.write(f'<!-- line {i} -->\n{l}\n\n')
    # PROVENANCE
    with open(os.path.join(d,'PROVENANCE.md'),'w') as pv:
        pv.write(f"# Provenance: {places[pid]['name']} ({pid})\n\nEvery file below was copied unchanged (inbox tokens blanked) into this folder from a PrompTugal repository, on the original path (website files at `history/<path>`, other repositories at `history/other-repos/<repo>/<path>`). Nothing was deleted at the source. Files marked *shared* are the by-place programme's common documents, copied into every place. `README-rows.md` was written here from the guidance README.\n\nFiles copied: {nfiles}\n\n| Source repository | Path | Last commit | Date | Note |\n|---|---|---|---|---|\n")
        for repo,p,c,ref,shared in prov:
            note=('shared; ' if shared else '')+('' if ref=='HEAD' else ref)
            pv.write(f"| {repo} | `{p}` | [{c['h'][:10]}](https://github.com/PrompTugal/{repo}/commit/{c['h']}) | {c['d']} | {note} |\n" if c else f"| {repo} | `{p}` | n/a | | {note} |\n")
    with open(os.path.join(d,'git-log.md'),'w') as gl:
        log.sort(key=lambda x:x[0])
        gl.write(f"# Git log: {places[pid]['name']} ({pid})\n\nEvery commit that touched this place's paths, oldest first: date, repository, commit link, author, subject, and how many of the place's paths it touched.\n\nCommits: {len(log)}\n\n| Date (UTC offset as committed) | Repository | Commit | Author | Subject | Paths |\n|---|---|---|---|---|---|\n")
        for dt,repo,c,hit in log:
            s=c['s'].replace('|','\\|')
            gl.write(f"| {dt} | {repo} | [{c['h'][:10]}](https://github.com/PrompTugal/{repo}/commit/{c['h']}) | {c['a']} | {s} | {len(hit)} |\n")
    print(pid,'files',nfiles,'commits',len(log),'rows',len(rows))
if __name__=='__main__': main(sys.argv[1],sys.argv[2])
