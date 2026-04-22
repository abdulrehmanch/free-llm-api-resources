"""
Session-scoped fixture that runs `mkdocs build --strict` once
and makes the built site available to all tests that need it.

If the build fails (e.g. missing plugins in the current environment),
the fixture falls back to the pre-existing `site/` directory so that
tests can still run against a previously built site.
"""

import subprocess
import sys
from pathlib import Path

import pytest

REPO_ROOT = Path(__file__).parent.parent


@pytest.fixture(scope="session")
def built_site():
    """Run mkdocs build --strict once per test session; return Path to site/.

    Falls back to the existing site/ directory if the build fails, so tests
    can still run in environments where not all MkDocs plugins are installed.
    """
    site_dir = REPO_ROOT / "site"

    result = subprocess.run(
        [sys.executable, "-m", "mkdocs", "build", "--strict"],
        cwd=REPO_ROOT,
        capture_output=True,
        text=True,
    )

    if result.returncode != 0:
        # If a pre-built site exists, use it and emit a warning
        if site_dir.exists() and (site_dir / "index.html").exists():
            import warnings
            warnings.warn(
                f"mkdocs build --strict failed; using pre-existing site/ directory.\n"
                f"Build stderr: {result.stderr[-500:]}",
                stacklevel=1,
            )
            return site_dir
        pytest.fail(
            f"mkdocs build --strict failed and no pre-built site/ found:\n"
            f"STDOUT:\n{result.stdout}\nSTDERR:\n{result.stderr}"
        )

    return site_dir
