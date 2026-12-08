#!/bin/bash
# B6 manual checklist TRANSPORT RUNNER (operator adaptation, not checklist text).
# Delivers one checklist code block non-interactively. Block files are verbatim checklist text.
# usage: run.sh <block-file-name> <pre|sess|env|post>
set -u
name=$1; mode=$2
src=/home/jarvisadmin/blocks/$name
umask 022
cd /
hdr() { echo "##### TRANSPORT BLOCK $name mode=$mode start=$(date -Is) sha256=$(sha256sum < "$1" | cut -c1-64)"; }
case "$mode" in
  pre)
    hdr "$src"; bash -v "$src" 2>&1; echo "##### TRANSPORT END $name rc=$? end=$(date -Is)";;
  sess|env)
    install -d -m 0700 /root/b6m/blocks
    install -m 0600 "$src" "/root/b6m/blocks/$name"
    f=/root/b6m/blocks/$name
    be=; [ "$mode" = env ] && be=/root/b6m/env.sh
    { hdr "$f"; [ -n "$be" ] && echo "##### BASH_ENV=$be (re-entry: env.sh sourced, checklist 3.1)"; BASH_ENV=$be bash -v "$f"; echo "##### TRANSPORT END $name rc=$? end=$(date -Is)"; } 2>&1 | tee -a /root/b6m/session.log;;
  post)
    install -m 0600 "$src" "/root/b6m/blocks/$name"; f=/root/b6m/blocks/$name
    hdr "$f"; BASH_ENV=/root/b6m/env.sh bash -v "$f" 2>&1; echo "##### TRANSPORT END $name rc=$? end=$(date -Is)";;
  *) echo "bad mode"; exit 2;;
esac