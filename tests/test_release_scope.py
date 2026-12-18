"""Tests for deciding when to skip a versioned release."""

import pytest

from scripts.release_scope import is_non_release_diff


@pytest.mark.parametrize(
    ("paths", "skip"),
    [
        ([], True),
        ([b"README.md", b"docs/WAN_POLLING.md"], True),
        ([b"docs/releases/0.3.7.md"], True),
        ([b".github/workflows/release.yml", b"scripts/release_scope.py"], True),
        ([b"tests/test_release_scope.py"], True),
        ([b"README.md", b"custom_components/speedport_smart/hub.py"], False),
        ([b"custom_components/speedport_smart/manifest.json"], False),
        ([b"custom_components/speedport_smart/README.md"], False),
        ([b"hacs.json"], False),
        ([b"pyproject.toml"], False),
        ([b".github/workflows/ci.yml"], False),
        ([b"scripts/build_release.py"], False),
        ([b"docs/tool.py"], False),
        ([b"docs-old/README.md"], False),
    ],
)
def test_release_scope(paths: list[bytes], *, skip: bool) -> None:
    """Skip prose and release policy without skipping shipped or other files."""
    assert is_non_release_diff(paths) is skip
