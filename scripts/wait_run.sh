#!/usr/bin/env bash
# wait_run.sh WORKFLOW: wait for this commit's run of a workflow, then print each step.
set -euo pipefail
repo=AlexGHerrera/rattle-vs-python sha=$(git rev-parse HEAD) id=
for _ in $(seq 24); do
  id=$(gh api "repos/$repo/actions/workflows/$1.yml/runs?head_sha=$sha" --jq '.workflow_runs[0].id // empty'); [ -n "$id" ] && break; sleep 5
done
[ -n "$id" ] || { echo "no run of $1 for $sha"; exit 1; }
until [ "$(gh api "repos/$repo/actions/runs/$id" --jq .status || true)" = completed ]; do sleep 10; done
gh api "repos/$repo/actions/runs/$id/jobs" --jq '.jobs[]|"run '"$id"' job \(.id) \(.conclusion)",(.steps[]|select(.conclusion!="skipped")|"\(.name): \(.conclusion) \(.started_at) \(.completed_at)")'
