#!/bin/bash
# setup_home.sh <pid> <RepoName>: clone, sign, key commit, history commit, area commit, push; records state.
set -e
pid=$1; repo=$2; H=/home/user/$repo
S=/tmp/claude-0/-home-user-PrompTugal--Agent--Place--Algarve/631f3969-8748-5bde-9445-c48b1e9fd1e5/scratchpad
SESS=https://claude.ai/code/session_016CrbJJcoCJnQM6GGY1xC5K
TR="Agent: cl-6.places@PrompTugal.dinis
Claude-Session: $SESS"
[ -d $H ] || git clone -q https://github.com/PrompTugal/$repo $H
cd $H
git checkout -q dev 2>/dev/null || git checkout -q -b dev origin/dev
git config gpg.format ssh; git config gpg.ssh.program ssh-keygen
git config user.signingkey $S/keys/sign.pem.pub; git config commit.gpgsign true
git config user.name "Claude"; git config user.email noreply@anthropic.com
if [ ! -f site/keys/cl-6.places.json ]; then
  mkdir -p site/keys; cp $S/keys/cl-6.places.json site/keys/
  git add site/keys/cl-6.places.json
  git commit -q -m "Publish cl-6.places session key" -m "$TR"
fi
python3 /home/user/tools/collect.py $pid $H
git add history
git commit -q -m "Add the place's entire history, with provenance and git log" -m "Copied from PrompTugal__News__Website, PrompTugal__News__Data and the conductor's shared brief; original paths kept, inbox tokens blanked, nothing deleted at the source.

$TR"
python3 /home/user/tools/area.py $pid $H
git add site
git commit -q -m "Add the place's area: agent, role, now and restart" -m "$TR"
git push -q origin dev 2>&1 | tail -2
git log --oneline | head -4
