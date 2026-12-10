"""Regression tests for automatically assigned release versions."""

from __future__ import annotations

import pytest

from scripts.automatic_release import GitHubRelease, allocate_version

SHA = "a" * 40


def release(
    tag: str, *, prerelease: bool = False, draft: bool = False, body: str = ""
) -> GitHubRelease:
    """Construct the GitHub fields used for version selection."""
    return {"tag_name": tag, "prerelease": prerelease, "draft": draft, "body": body}


@pytest.mark.parametrize(
    ("channel", "source", "expected"),
    [
        ("stable", "0.3.2", "0.3.11"),
        ("beta", "0.3.2", "0.3.11-beta.18.1"),
        ("stable", "0.4.0", "0.4.0"),
        ("beta", "0.4.0", "0.4.0-beta.18.1"),
    ],
)
def test_allocate_above_highest_published_stable(
    channel: str, source: str, expected: str
) -> None:
    """Allocate numerically; ignore drafts, betas and unrelated tags."""
    releases = [
        release("v0.3.10"),
        release("v0.3.9"),
        release("v0.5.0-beta.1.1", prerelease=True),
        release("v0.6.0", draft=True),
        release("example"),
    ]
    version, _ = allocate_version(
        source, releases, channel=channel, sha=SHA, run_number=18, pull_request=16
    )
    assert version == expected


@pytest.mark.parametrize("channel", ["stable", "beta"])
@pytest.mark.parametrize("draft", [True, False])
def test_reuse_allocation_for_same_revision(channel: str, *, draft: bool) -> None:
    """A rerun finds the same release even when the version floor moves."""
    version, marker = allocate_version(
        "0.3.2",
        [release("v0.3.2")],
        channel=channel,
        sha=SHA,
        run_number=18,
        pull_request=16,
    )
    existing = release(
        f"v{version}", prerelease=channel == "beta", draft=draft, body=marker
    )
    assert allocate_version(
        "0.3.2",
        [release("v0.3.4"), existing],
        channel=channel,
        sha=SHA,
        run_number=19,
        pull_request=16,
    ) == (version, marker)


def test_reject_duplicate_provenance() -> None:
    """An ambiguous allocation cannot replace or mutate a release."""
    marker = f"<!-- speedport-release:stable:{SHA} -->"
    with pytest.raises(ValueError, match="More than one release"):
        allocate_version(
            "0.3.2",
            [release("v0.3.3", body=marker), release("v0.3.4", body=marker)],
            channel="stable",
            sha=SHA,
            run_number=18,
        )
