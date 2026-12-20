#!/usr/bin/env bash
# Wait for the newest run of this commit, then print each step and the build's errors.
set -euo pipefail
repo=AlexGHerrera/rattle-vs-python sha=$(git rev-parse HEAD) id=
for _ in $(seq 24); do
  id=$(gh api "repos/$repo/actions/runs?head_sha=$sha" --jq '.workflow_runs[0].id // empty'); [ -n "$id" ] && break; sleep 5
done
[ -n "$id" ] || { echo "no run for $sha"; exit 1; }
until [ "$(gh api "repos/$repo/actions/runs/$id" --jq .status || true)" = completed ]; do sleep 20; done
gh api "repos/$repo/actions/runs/$id/jobs" --jq '.jobs[]|"run '"$id"' job \(.id) \(.conclusion)",(.steps[]|"\(.name): \(.conclusion) \(.started_at) \(.completed_at)")'
