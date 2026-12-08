"""The release archive carries the license and the notices.

The Marketplace, HACS and the release zip install only
``custom_components/davis_vantage``, so the GPL text, NOTICE.md and the
upstream MIT and BSD notices must live inside that folder. These tests fail if
a copy goes missing from the archive or drifts from the repository root.
"""

from __future__ import annotations

import zipfile
from pathlib import Path

from scripts.build_release_artifacts import build_archive

REPOSITORY = Path(__file__).resolve().parents[1]
INTEGRATION = REPOSITORY / "custom_components" / "davis_vantage"

SHIPPED_NOTICES = (
    "LICENSE",
    "NOTICE.md",
    "licenses/MIT-davis_vantage.txt",
    "licenses/BSD-PyLink.txt",
)


def test_integration_copies_match_the_root() -> None:
    """The shipped LICENSE and NOTICE.md are the same bytes as the root files."""
    for name in ("LICENSE", "NOTICE.md"):
        assert (INTEGRATION / name).read_bytes() == (REPOSITORY / name).read_bytes(), name


def test_root_license_is_gpl_3() -> None:
    """GitHub, and through it the Marketplace and HACS, detect GPL-3.0 from the root file."""
    text = (REPOSITORY / "LICENSE").read_text(encoding="utf-8")
    assert text.lstrip().startswith("GNU GENERAL PUBLIC LICENSE")
    assert "Version 3, 29 June 2007" in text


def test_release_archive_contains_the_notices(tmp_path: Path) -> None:
    """Every license and notice file ends up in the built release zip."""
    output = tmp_path / "davis_vantage.zip"
    build_archive(REPOSITORY, output)
    with zipfile.ZipFile(output) as archive:
        names = set(archive.namelist())
        for name in SHIPPED_NOTICES:
            assert name in names, name
            assert archive.read(name) == (INTEGRATION / name).read_bytes(), name
