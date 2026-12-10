#!/usr/bin/env bash
# Exercise the beta comment without a network or GitHub token.
set -euo pipefail

script="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)/comment_beta_release.sh"
test_dir="$(mktemp -d)"
trap 'rm -rf -- "$test_dir"' EXIT
export PATH="$test_dir:$PATH"
export GITHUB_SERVER_URL=https://github.example
export GITHUB_REPOSITORY=example/integration
export PR_NUMBER=19 CI_RUN_ID=123 TAG=v0.3.4-beta.20.1
export SOURCE_SHA=abcdef123456abcdef123456abcdef123456abcd
export MOCK_COMMENTS="$test_dir/comments.json" MOCK_POST="$test_dir/post.txt"
marker="<!-- speedport-beta-comment:$PR_NUMBER:$SOURCE_SHA -->"

cat >"$test_dir/gh" <<'MOCK'
#!/usr/bin/env bash
set -euo pipefail
case "$*" in
  "api repos/example/integration/issues/19/comments --paginate --slurp")
    cat "$MOCK_COMMENTS" ;;
  "api --method POST repos/example/integration/issues/19/comments -f body="*)
    [[ "$#" == 7 && "$7" == "--silent" ]]
    printf "%s\n" "${6#body=}" >"$MOCK_POST" ;;
  *) exit 99 ;;
esac
MOCK
chmod +x "$test_dir/gh"

# A manually copied marker does not suppress the real bot announcement.
jq -n --arg marker "$marker" '[[{user:{login:"maintainer"},body:$marker}]]' >"$MOCK_COMMENTS"
bash "$script"
grep -Fx "$marker" "$MOCK_POST"
grep -F "/releases/tag/$TAG" "$MOCK_POST"
grep -F "/releases/download/$TAG/speedport_smart.zip" "$MOCK_POST"
grep -F "/actions/runs/$CI_RUN_ID" "$MOCK_POST"

# The same bot marker, even on a later page, suppresses duplicates.
rm -- "$MOCK_POST"
jq -n --arg marker "$marker" '[[],[{user:{login:"github-actions[bot]"},body:$marker}]]' >"$MOCK_COMMENTS"
bash "$script"
test ! -e "$MOCK_POST"

# A new head still gets a comment.
SOURCE_SHA=1111111111111111111111111111111111111111 TAG=v0.3.4-beta.21.1 bash "$script"
grep -F "/releases/tag/v0.3.4-beta.21.1" "$MOCK_POST"

# A failed or malformed read, or an invalid tag, must not post.
rm -- "$MOCK_POST" "$MOCK_COMMENTS"
if bash "$script" || TAG=v0.3.4 bash "$script"; then
  echo "Expected the beta announcement to fail closed." >&2
  exit 1
fi
printf '{broken JSON' >"$MOCK_COMMENTS"
if bash "$script"; then
  echo "Expected malformed comment data to fail closed." >&2
  exit 1
fi
test ! -e "$MOCK_POST"

echo "Beta release comment fixtures passed."
