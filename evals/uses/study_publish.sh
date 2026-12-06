#!/usr/bin/env bash
# Every 30 min: refresh the study summary and push it to main (Vercel deploys on push).
cd "$(dirname "$0")/../.." || exit 1
export GIT_CONFIG_COUNT=1 GIT_CONFIG_KEY_0=commit.gpgsign GIT_CONFIG_VALUE_0=false
while true; do
  python3 evals/uses/study.py summary >/dev/null 2>&1
  git add site/public/study/latest.json evals/uses/study/tests.jsonl evals/uses/study/runs.jsonl \
          evals/uses/study/judged.jsonl evals/uses/study/summary.json 2>/dev/null
  if ! git diff --cached --quiet; then
    git commit -qm "study: live results $(date -u +%H:%MZ)

Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>
Claude-Session: https://claude.ai/code/session_01HyrAYUKvDtLVpUfnKvEfGF"
    ok=failed
    for i in 1 2 3 4; do
      git fetch -q origin main && git merge -q --no-edit FETCH_HEAD && \
      git push -q origin HEAD:main && git push -q origin HEAD:claude/zen-heisenberg-dcu68j && ok=pushed && break
      sleep $((i*15))
    done
    echo "$(date -u +%FT%TZ) $ok"
  fi
  sleep 1800
done
