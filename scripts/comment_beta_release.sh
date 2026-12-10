#!/usr/bin/env bash
# Announce one verified beta per PR revision, even if a workflow is rerun.
set -euo pipefail

[[ "$PR_NUMBER" =~ ^[1-9][0-9]*$ ]]
[[ "$CI_RUN_ID" =~ ^[1-9][0-9]*$ ]]
[[ "$SOURCE_SHA" =~ ^[0-9a-f]{40}$ ]]
[[ "$TAG" =~ ^v[0-9]+\.[0-9]+\.[0-9]+-beta\.[1-9][0-9]*\.1$ ]]

comments_path="repos/$GITHUB_REPOSITORY/issues/$PR_NUMBER/comments"
marker="<!-- speedport-beta-comment:$PR_NUMBER:$SOURCE_SHA -->"
comments="$(gh api "$comments_path" --paginate --slurp)"
already_announced="$(jq -r --arg marker "$marker" '
  any(.[][]; .user.login == "github-actions[bot]" and
    ((.body // "") | split("\n") | index($marker) != null))
' <<<"$comments")"
if [[ "$already_announced" == "true" ]]; then
  echo "This beta has already been announced."
  exit 0
fi

repo_url="$GITHUB_SERVER_URL/$GITHUB_REPOSITORY"
release_url="$repo_url/releases/tag/$TAG"
download_url="$repo_url/releases/download/$TAG/speedport_smart.zip"
printf -v body '%s\nBeta [`%s`](%s) is available for commit `%s`.\n\n[Download ZIP](%s) · [Passing CI](%s/actions/runs/%s)' \
  "$marker" "$TAG" "$release_url" "$SOURCE_SHA" "$download_url" "$repo_url" "$CI_RUN_ID"
gh api --method POST "$comments_path" -f "body=$body" --silent
