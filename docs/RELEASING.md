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

A PR merged into **main** publishes a stable release after the post-merge
CI run succeeds for that exact merge result. Branch pushes, PR checks,
scheduled runs and direct pushes without a corresponding merged PR do not
publish stable releases. Main push CI runs and release runs are queued, so
nearby merges do not cancel one another. A late rerun cannot put older code
into a new stable release after a newer commit has already shipped.

GitHub generates the change list. Add human-written notes under
**docs/releases/X.Y.Z.md** when a release needs additional upgrade guidance.
The tag and release notes identify the tested commit; reruns verify the
original release rather than replacing it.

## Beta releases

Apply the **beta** label to an open, same-repository PR targeting **main** to
request a prerelease. If the label does not exist, create it in the repository
first. CI runs when the label is added or the branch is updated. All four
release checks must pass on the current PR head. A fork, closed PR, removed
label, or outdated revision cannot publish. A plain feature-branch push is
not itself a beta request.

GitHub prereleases do not replace the latest stable release. Marketplace or
HACS users can enable prereleases and choose the exact beta when testing.
A rerun for the same PR and commit does not create another beta.

## What CI establishes

The four checks cover the pinned minimum and current Home Assistant test
lanes, Hassfest, and HACS. The pinned Home Assistant versions are **2025.12.0**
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
