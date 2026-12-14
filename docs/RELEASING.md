# Release process

Telekom Speedport Smart publishes GitHub releases with **speedport_smart.zip**
and **SHA256SUMS**. The workflow publishes both assets before making the release
available to HACS and Marketplace.

## Automatic versions

The highest published stable tag sets the version floor. A new release uses
the next patch, or the source version if it is higher. For example, with
**v0.3.2** published and no higher source version, the next stable is
**v0.3.3**, and an eligible prerelease is **v0.3.3-beta.RUN.1**.

The manifest and **pyproject.toml** still agree on a plain source version. No
version commit is needed for routine releases. The archive is stamped with
its resolved version without modifying the checkout. Update both source
versions together only when deliberately requesting a higher version floor.

## Stable releases

A release-eligible PR merged into **main** publishes a stable release after the post-merge
CI and CodeQL runs succeed for that exact merge result. Branch pushes, PR checks,
scheduled runs and direct pushes without a corresponding merged PR do not
publish stable releases. Main push CI runs and release runs are queued, so
nearby merges do not cancel one another. A late rerun cannot put older code
into a new stable release after a newer commit has already shipped.

GitHub generates the change list. Add human-written notes under
**docs/releases/X.Y.Z.md** when a release needs additional upgrade guidance.
The tag and release notes identify the tested commit; reruns verify the
original release rather than replacing it.

## Documentation-only changes

All PRs still run CI and CodeQL. The release workflow skips publication when the
diff contains only Markdown documentation or the dedicated release-policy files.
For betas it compares the tested PR head with its merge base on `main`; for stable
releases it compares the tested merge commit with the last published stable tag.
A later release with integration or other non-documentation changes carries the
updated docs. The Marketplace repository page uses a versioned README, so merging
a docs-only PR updates GitHub but not the README at an existing Marketplace version.

## Beta releases

Every release-eligible open PR from this repository targeting **main** publishes
a prerelease automatically after all CI and CodeQL checks pass on its exact current head. No label is needed. A new commit runs CI again and gets its own beta
after passing. Failed checks, closed PRs, and runs for superseded commits
do not publish. Fork PRs still run CI but cannot publish to the official
prerelease channel. Plain feature-branch pushes do not publish.

After both release assets are available, the workflow posts one PR comment
with the tag, tested commit, and links to the ZIP and CI run. Rerunning the
same PR and commit reuses the release and only posts if its comment is
missing. A prerelease does not replace the latest stable. Marketplace or
HACS users can enable prereleases and choose the exact beta when testing.

## What CI establishes

CI covers the pinned minimum and current Home Assistant test lanes, Hassfest,
and HACS. The release gate requires every CI job to succeed, plus the separate
CodeQL run for the same commit and its PR summary check, when applicable.
It waits briefly for the scan; a failed, missing, or timed-out result blocks
publication. Retry the release workflow after the exact revision passes. The pinned Home Assistant versions are **2025.12.0**
and **2026.8.3**; a green run does not establish a result on newer Home
Assistant releases or physical routers. PR CI checks out the exact head for
packaging; post-merge CI tests the resulting **main** commit before publishing.

The archive contains only integration runtime files at its root. Its manifest
version must equal the GitHub tag (without the leading v). Tests, notes, caches
and local diagnostics do not belong in the archive.

## Recovery

Do not move published tags or replace assets. If CI fails, fix the source
and rerun the appropriate checks. If an incomplete tag or draft already
exists, inspect it and its assets before retrying. The workflow refuses to
reuse mismatched tags, incomplete releases, or changed archive contents.
