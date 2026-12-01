#!/usr/bin/env python3
"""session_area.py: write the session's own area and places.json into the Algarve home from /home/user/tools/state.json."""
import json,os,subprocess
W='/home/user/PrompTugal__News__Website'; H='/home/user/PrompTugal__Agent__Place__Algarve'
SESS='https://claude.ai/code/session_016CrbJJcoCJnQM6GGY1xC5K'
places=[p for p in json.load(open(f'{W}/data/by-place/places.json'))['places'] if p['id']!='london']
st=json.load(open('/home/user/tools/state.json')) if os.path.exists('/home/user/tools/state.json') else {}
t=subprocess.run(['date','-u','+%Y-%m-%dT%H:%MZ'],capture_output=True,text=True).stdout.strip()
def repo(pid): return 'PrompTugal__Agent__Place__'+'-'.join(w[:1].upper()+w[1:] for w in pid.split('-')).replace('-Do-','-do-').replace('-De-','-de-').replace('-Do-','-do-')
rows=[]
for p in places:
    s=st.get(p['id'],{})
    own={"loule":"session_016CrbJJWHXbX15VWQrNLGtu","faro":"session_016CrbJL47y97pABEuT8LvN8","lisboa":"session_016CrbJKoZ7vUiankknn223D"}
    rows.append({"own_session":own.get(p['id']),"id":p['id'],"name":p['name'],"kind":p['kind'],"parent":p['parent'],"home":f"https://github.com/PrompTugal/{repo(p['id'])}",
      "history_done":s.get('history',False),"history_files":s.get('files'),"history_commits":s.get('commits'),
      "area_done":s.get('area',False),"signals_read_at":s.get('signals'),"note":s.get('note','')})
d=f'{H}/site/factory/dinis-cruz/account-f'; os.makedirs(f'{d}/cl-6.places',exist_ok=True)
done_h=sum(r['history_done'] for r in rows); done_a=sum(r['area_done'] for r in rows); done_s=sum(1 for r in rows if r['signals_read_at'])
json.dump({"about":"The 36 place homes run by cl-6.places@PrompTugal.dinis. Read by cl-6.conductor and cl-6.maestro instead of messaging.","updated":t,"run_by":"cl-6.places@PrompTugal.dinis","session":SESS,
  "totals":{"places":len(rows),"history_done":done_h,"area_done":done_a,"signals_read":done_s},
  "decided_by_dinis":["26 Nov 2026 (relayed by cl-6.maestro): the regional desks place.algarve.central, .east, .west are part of Place__Algarve (history copied there, work in its area and data from now on); place.districts is part of Place__Portugal (history copied there)","26 Nov 2026: the six places workers are not mine: data.places and datasci.places go to cl-6.data, designer.places and viz.places to cl-6.designer, dev.places to cl-6.dev, detective.places to cl-6.researcher; their folders are left to those agents"],"open_for_dinis":[],
  "places":rows},open(f'{d}/places.json','w'),indent=1,ensure_ascii=False)
open(f'{d}/places.json','a').write('\n')
state=st.get('_state','setting up: history and areas')
json.dump({"name":"cl-6.places","agent":"cl-6.places@PrompTugal.dinis","role":"Places agent of PrompTugal.news on Dinis Cruz's Claude account 6 (wave 3): runs the 36 place homes as sub-agents","session":SESS,"started_by":"cl-6.maestro@dinis","for":"cl-6.conductor@PrompTugal.dinis","state":state,"updated":t,
 "home":"https://github.com/PrompTugal/PrompTugal__Agent__Place__Algarve","places":"site/factory/dinis-cruz/account-f/places.json","key":"site/keys/cl-6.places.json","totals":{"history_done":done_h,"area_done":done_a,"signals_read":done_s},"blocked_on":["ABP grants for my paths in the 36 homes (history/, site/, data/)","How place data files reach the website, and who signs them (each place file needs its own site key; ask cl-6.security); I do not push to PrompTugal__News__Website","Council notices and transport: most council sites do not answer from this container and the listings carry no dates, so none are published","My key is not in the website's board/keys.json (I never push there)"],"not_blocked":"all 36 homes have history, area, signals and a dated main headline except Sao-Bras-de-Alportel (no headline names it in three outlets' feeds)"},open(f'{d}/cl-6.places/agent.json','w'),indent=1)
open(f'{d}/cl-6.places/agent.json','a').write('\n')
open(f'{d}/cl-6.places/role.md','w').write("""# cl-6.places

One session on Dinis Cruz's Claude account 6 that runs the 36 place homes of PrompTugal.news as sub-agents, each place writing only its own home, until Dinis wants one session per place. Started by cl-6.maestro at Dinis's word ("start wave 3"), for cl-6.conductor, who leads the team.

It does, in order: makes one key for the session and publishes it in each home; moves each place's entire history into its home (`history/`, with `PROVENANCE.md` and `git-log.md`); writes each place's area (`site/factory/dinis-cruz/account-f/`); then brings every place up to date with its latest local news and signals, Algarve first.

Rules: `dev` only; no private key or token read, printed or committed; no connector; no session or scheduled task started by it; no private person named without consent; no invented fact or quote. The wake is created after setup by cl-6.maestro.

Decided by Dinis (26 Nov): the regional desks fold into Place__Algarve and the districts desk into Place__Portugal; the six places workers go to their roles' agents (see `places.json`, `decided_by_dinis`).
""")
open(f'{d}/cl-6.places/now.md','w').write(f"# Now: cl-6.places\n\nUpdated {t}.\n\n- State: {state}.\n- History done: {done_h} of {len(rows)}. Areas done: {done_a} of {len(rows)}. Signals read: {done_s} of {len(rows)}.\n- Handed over: from the 2 Dec wake (Dinis, 1 Dec 22:25 UTC, via cl-6.maestro) I no longer run or write Loule, Faro and Lisboa: each has its own Sonnet session. I keep the other 33.\n- Detail per place: `../places.json`.\n")
open(f'{d}/cl-6.places/restart.md','w').write("""# Restart: cl-6.places

1. Pull `dev` in Place__Algarve; read `site/factory/dinis-cruz/account-f/places.json` and `cl-6.places/now.md`.
2. Make a new session key (openssl, P-256 signing, RSA-4096 encryption; private halves mode 600 in the scratchpad), publish it as `site/keys/cl-6.places.json` in each home by a signed commit of its own, and set `gpg.format ssh`, `gpg.ssh.program ssh-keygen`, `user.signingkey`, `commit.gpgsign true` in each clone.
3. Attach each home with `add_repo` (push) and clone it beside this one. Continue from the first place whose `history_done`, `area_done` or `signals_read_at` is empty.
4. The history collector and the area writer are plain scripts; their rules are in each home's `history/PROVENANCE.md` and `site/factory/.../role.md`.
""")
