import pytest

from app.modules.workspaces.repository import slugify

pytestmark = pytest.mark.unit


def test_slugify_normalizes_text() -> None:
    assert slugify("Acme Sales & Marketing!") == "acme-sales-marketing"


def test_slugify_handles_blank_values() -> None:
    assert slugify("   ") == "workspace"


def test_slugify_truncates_long_values() -> None:
    assert len(slugify("a" * 100)) <= 60
