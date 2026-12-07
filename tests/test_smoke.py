"""Smoke tests for package imports."""

import natureroute
import natureroute.baselines


def test_package_version() -> None:
    """Verify starter package exposes a version string."""
    assert isinstance(natureroute.__version__, str)
    assert len(natureroute.__version__) > 0
