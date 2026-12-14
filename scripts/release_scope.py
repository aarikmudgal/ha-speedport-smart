"""Classify tested Git diffs for the release workflow."""

from __future__ import annotations

import sys
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from collections.abc import Iterable

_RELEASE_POLICY_PATHS = frozenset(
    {
        b".github/workflows/release.yml",
        b"scripts/release_scope.py",
        b"tests/test_release_scope.py",
    }
)
_ROOT_DOCS = frozenset({b"README.md", b"CONTRIBUTING.md", b"ARCHITECTURE.md"})


def is_non_release_diff(paths: Iterable[bytes]) -> bool:
    """Return whether every changed path is prose or the release policy itself."""
    return all(
        path in _ROOT_DOCS
        or path in _RELEASE_POLICY_PATHS
        or (path.startswith(b"docs/") and path.endswith(b".md"))
        for path in paths
    )


def main() -> None:
    """Classify NUL-separated paths produced by git diff."""
    payload = sys.stdin.buffer.read()
    paths = payload.split(b"\0")[:-1]
    if payload and not payload.endswith(b"\0"):
        raise ValueError("Expected NUL-terminated Git paths")
    sys.stdout.write("yes\n" if is_non_release_diff(paths) else "no\n")


if __name__ == "__main__":
    main()
