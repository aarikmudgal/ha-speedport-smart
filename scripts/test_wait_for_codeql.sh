#!/usr/bin/env bash
# Verify release gating with mock GitHub responses and no credentials.
set -euo pipefail

script="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)/wait_for_codeql.sh"
fixture="$(mktemp -d)"
trap 'rm -rf -- "$fixture"' EXIT
export PATH="$fixture:$PATH" FIXTURE="$fixture"
export SOURCE_SHA=abcdef123456abcdef123456abcdef123456abcd
export GITHUB_REPOSITORY=example/integration PR_NUMBER=19 CHANNEL=beta

cat >"$fixture/gh" <<'MOCK'
#!/usr/bin/env bash
set -euo pipefail
case "$*" in
  *"actions/runs?head_sha=$SOURCE_SHA&event=dynamic"*) cat "$FIXTURE/runs.json" ;;
  *"actions/runs/400/attempts/2/jobs") cat "$FIXTURE/jobs.json" ;;
  *"commits/$SOURCE_SHA/check-runs?check_name=CodeQL"*) cat "$FIXTURE/checks.json" ;;
  *) exit 99 ;;
esac
MOCK
printf '#!/usr/bin/env bash\nexit 0\n' >"$fixture/sleep"
chmod +x "$fixture/gh" "$fixture/sleep"

write_runs() {
  jq -n --arg sha "$SOURCE_SHA" --arg branch "$1" --arg name "$2" \
    --arg conclusion "$3" '[{workflow_runs:[
    {id:400,run_attempt:2,head_sha:$sha,head_branch:$branch,
     name:$name,event:"dynamic",path:"dynamic/github-code-scanning/codeql",
     status:"completed",conclusion:$conclusion},
    {id:500,head_sha:"other",head_branch:$branch,status:"completed",conclusion:"failure",
     event:"dynamic",path:"dynamic/github-code-scanning/codeql"}
  ]}]' >"$fixture/runs.json"
}

write_check() {
  jq -n --arg sha "$SOURCE_SHA" --arg conclusion "$1" \
    '[{check_runs:[{id:20,head_sha:$sha,name:"CodeQL",
      app:{slug:"github-advanced-security"},conclusion:$conclusion}]}]' >"$fixture/checks.json"
}

assert_blocked() {
  if bash "$script" >"$fixture/stdout" 2>"$fixture/stderr"; then
    echo "Expected the release to be blocked." >&2
    exit 1
  fi
  grep -F "$1" "$fixture/stderr"
}

printf '[{"jobs":[{"conclusion":"success"},{"conclusion":"success"}]}]\n' >"$fixture/jobs.json"
write_runs refs/pull/19/head "PR #19" success
write_check success
bash "$script"

write_check failure
assert_blocked "The PR CodeQL check did not pass"
printf '[{"check_runs":[]}]\n' >"$fixture/checks.json"
assert_blocked "Timed out waiting for CodeQL"
write_runs refs/pull/19/head "PR #19" failure
assert_blocked "CodeQL run 400 did not pass"
write_runs refs/pull/20/head "PR #20" success
assert_blocked "Timed out waiting for CodeQL"

export CHANNEL=stable
write_runs main Scheduled success
assert_blocked "Timed out waiting for CodeQL"
write_runs main "Push on main" success
bash "$script"
printf '[{"jobs":[{"conclusion":"success"},{"conclusion":"skipped"}]}]\n' >"$fixture/jobs.json"
assert_blocked "missing or unsuccessful jobs"

echo "CodeQL release gate fixtures passed."
