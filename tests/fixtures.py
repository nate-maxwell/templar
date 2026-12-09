"""Shared objects between tests"""

from dataclasses import dataclass
from typing import Optional

from templar import PathResolver

import pytest


@dataclass
class VFXContext(object):
    show: Optional[str] = None
    episode: Optional[str] = None
    seq: Optional[str] = None
    shot: Optional[str] = None
    version: Optional[str] = None
    task: Optional[str] = None
    dcc: Optional[str] = None


@dataclass
class AssetContext(object):
    """Test context for asset paths."""

    dcc: Optional[str] = None
    project: Optional[str] = None
    asset_type: Optional[str] = None
    asset_name: Optional[str] = None
    version: Optional[str] = None
    category: Optional[str] = None
    variant: Optional[str] = None
    subcontext: Optional[str] = None
    file_type: Optional[str] = None


@pytest.fixture
def test_structure(tmp_path):
    """Create test directory structure and return root path."""
    # Create: shows/{demo,other}/seq/{ABC,DEF}/{0010,0020}
    for show in ["demo", "other"]:
        for seq in ["ABC", "DEF"]:
            for shot in ["0010", "0020"]:
                path = tmp_path / "shows" / show / "seq" / seq / shot
                path.mkdir(parents=True, exist_ok=True)
    return tmp_path


@pytest.fixture
def resolver():
    """Create PathResolver with test template."""
    resolver = PathResolver(VFXContext)
    resolver.register("shot", "shows/<show>/seq/<seq>/<shot>")
    return resolver
