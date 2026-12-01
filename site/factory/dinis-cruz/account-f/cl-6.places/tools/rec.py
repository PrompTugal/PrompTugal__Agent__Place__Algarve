import json,re,sys
pid,repo=sys.argv[1],sys.argv[2]
p='/home/user/tools/state.json';d=json.load(open(p))
h=open(f'/home/user/{repo}/history/PROVENANCE.md').read();g=open(f'/home/user/{repo}/history/git-log.md').read()
d[pid]={'history':True,'files':int(re.search(r'Files copied: (\d+)',h)[1]),'commits':int(re.search(r'Commits: (\d+)',g)[1]),'area':True}
json.dump(d,open(p,'w'));print(pid,d[pid])
