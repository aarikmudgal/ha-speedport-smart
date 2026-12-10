"""Allocate immutable Speedport release versions from published GitHub releases."""

from __future__ import annotations

import argparse
import json
import re
from pathlib import Path
from typing import TYPE_CHECKING, TypedDict

from scripts.release_metadata import STABLE_SEMVER, validate_repository

if TYPE_CHECKING:
    from collections.abc import Sequence


class GitHubRelease(TypedDict):
    """Fields used from a GitHub release record."""

    tag_name: str
    draft: bool
    prerelease: bool
    body: str | None


def version_key(version: str) -> tuple[int, int, int]:
    """Convert a canonical stable version to a numeric comparison key."""
    match = STABLE_SEMVER.fullmatch(version)
    if match is None:
        msg = f"Not a stable version: {version}"
        raise ValueError(msg)
    major, minor, patch = (int(part) for part in version.split("."))
    return major, minor, patch


def allocate_version(
    source_version: str,
    releases: Sequence[GitHubRelease],
    *,
    channel: str,
    sha: str,
    run_number: int,
    pull_request: int | None = None,
) -> tuple[str, str]:
    """Reuse the allocation for this source or allocate a fresh version."""
    if re.fullmatch(r"[a-f0-9]{40}", sha) is None:
        raise ValueError("Expected a complete source commit SHA")
    if channel == "beta":
        if pull_request is None or pull_request < 1 or run_number < 1:
            raise ValueError("Beta allocation needs a PR and positive run number")
        marker = f"<!-- speedport-release:beta:{pull_request}:{sha} -->"
    elif channel == "stable":
        marker = f"<!-- speedport-release:stable:{sha} -->"
    else:
        raise ValueError("Unknown release channel")

    stable_versions: list[tuple[int, int, int]] = []
    matches: list[str] = []
    for release in releases:
        version = release["tag_name"].removeprefix("v")
        if marker in (release["body"] or "").splitlines():
            valid = (
                re.fullmatch(r"[0-9]+\.[0-9]+\.[0-9]+-beta\.[1-9][0-9]*\.1", version)
                if channel == "beta"
                else STABLE_SEMVER.fullmatch(version)
            )
            if (
                not valid
                or not release["tag_name"].startswith("v")
                or release["prerelease"] != (channel == "beta")
            ):
                msg = "Release marker exists with an unexpected tag or channel"
                raise ValueError(msg)
            matches.append(version)
        if (
            not release["draft"]
            and not release["prerelease"]
            and release["tag_name"].startswith("v")
            and STABLE_SEMVER.fullmatch(version)
        ):
            stable_versions.append(version_key(version))

    if len(matches) > 1:
        raise ValueError("More than one release matches the tested revision")
    if matches:
        return matches[0], marker

    base = version_key(source_version)
    if stable_versions:
        major, minor, patch = max(stable_versions)
        base = max(base, (major, minor, patch + 1))
    version = ".".join(str(part) for part in base)
    if channel == "beta":
        version = f"{version}-beta.{run_number}.1"
    return version, marker


def main() -> None:
    """Write the selected tag and provenance to release staging files."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--source", type=Path, required=True)
    parser.add_argument("--releases", type=Path, required=True)
    parser.add_argument("--channel", choices=("stable", "beta"), required=True)
    parser.add_argument("--sha", required=True)
    parser.add_argument("--run-number", type=int, required=True)
    parser.add_argument("--pull-request", type=int)
    parser.add_argument("--github-output", type=Path, required=True)
    parser.add_argument("--notes", type=Path, required=True)
    args = parser.parse_args()
    version, marker = allocate_version(
        validate_repository(args.source),
        json.loads(args.releases.read_text(encoding="utf-8")),
        channel=args.channel,
        sha=args.sha,
        run_number=args.run_number,
        pull_request=args.pull_request,
    )
    notes = [marker, "", f"Tested commit: `{args.sha}`."]
    if args.pull_request is not None:
        notes.append(f"Pull request: #{args.pull_request}.")
    if args.channel == "stable":
        path = args.source / "docs" / "releases" / f"{version}.md"
        if path.is_file() and not any(
            part.is_symlink() for part in (path, path.parent, path.parent.parent)
        ):
            notes.extend(("", path.read_text(encoding="utf-8").strip()))
    args.notes.write_text("\n".join(notes) + "\n", encoding="utf-8")
    with args.github_output.open("a", encoding="utf-8") as output:
        output.write(f"version={version}\ntag=v{version}\n")


if __name__ == "__main__":
    main()
