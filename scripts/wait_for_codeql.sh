#!/usr/bin/env bash
# Wait for the default CodeQL checks on the exact revision about to ship.
set -euo pipefail

[[ "$SOURCE_SHA" =~ ^[0-9a-f]{40}$ ]]
case "$CHANNEL" in
  beta)
    [[ "$PR_NUMBER" =~ ^[1-9][0-9]*$ ]]
    scan_branch="refs/pull/$PR_NUMBER/head"
    ;;
  stable) scan_branch=main ;;
  *) exit 1 ;;
esac

for ((poll = 1; poll <= 20; poll++)); do
  runs="$(gh api --paginate --slurp \
    "repos/$GITHUB_REPOSITORY/actions/runs?head_sha=$SOURCE_SHA&event=dynamic&per_page=100")"
  run="$(jq -c --arg sha "$SOURCE_SHA" --arg branch "$scan_branch" '
    map(.workflow_runs) | flatten | map(select(
      .head_sha == $sha and .head_branch == $branch and
      .event == "dynamic" and .path == "dynamic/github-code-scanning/codeql" and
      ($branch != "main" or .name == "Push on main")))
    | max_by(.id) // empty
  ' <<<"$runs")"
  if [[ -n "$run" && "$(jq -r .status <<<"$run")" == "completed" ]]; then
    run_id="$(jq -r .id <<<"$run")"
    run_attempt="$(jq -r .run_attempt <<<"$run")"
    [[ "$run_id" =~ ^[1-9][0-9]*$ && "$run_attempt" =~ ^[1-9][0-9]*$ ]]
    if [[ "$(jq -r .conclusion <<<"$run")" != "success" ]]; then
      echo "CodeQL run $run_id did not pass; no release was published." >&2
      exit 1
    fi
    jobs="$(gh api --paginate --slurp \
      "repos/$GITHUB_REPOSITORY/actions/runs/$run_id/attempts/$run_attempt/jobs")"
    if ! jq -e 'map(.jobs) | flatten | length > 0 and all(.[]; .conclusion == "success")' \
      <<<"$jobs" >/dev/null; then
      echo "CodeQL run $run_id has missing or unsuccessful jobs." >&2
      exit 1
    fi
    if [[ "$CHANNEL" == "stable" ]]; then
      echo "CodeQL passed for the exact merge commit."
      exit 0
    fi

    # Default setup also reports a separate CodeQL result on pull requests.
    checks="$(gh api --paginate --slurp \
      "repos/$GITHUB_REPOSITORY/commits/$SOURCE_SHA/check-runs?check_name=CodeQL&per_page=100")"
    summary="$(jq -r --arg sha "$SOURCE_SHA" '
      map(.check_runs) | flatten | map(select(
        .head_sha == $sha and .name == "CodeQL" and
        .app.slug == "github-advanced-security"))
      | max_by(.id) | .conclusion // empty
    ' <<<"$checks")"
    case "$summary" in
      success) echo "CodeQL passed for the exact PR head."; exit 0 ;;
      "") ;;
      *) echo "The PR CodeQL check did not pass; no release was published." >&2; exit 1 ;;
    esac
  fi
  if ((poll < 20)); then sleep 30; fi
done
echo "Timed out waiting for CodeQL on $SOURCE_SHA; no release was published." >&2
exit 1
