"""Every dashboard page renders from the committed results without an exception."""

from pathlib import Path

import pytest
from streamlit.testing import v1 as st_testing

APP = Path(__file__).resolve().parents[1] / "app"
PAGES = [
    "overview.py",
    *sorted(p.relative_to(APP).as_posix() for p in (APP / "pages").glob("*.py")),
]


@pytest.mark.parametrize("page", PAGES)
def test_page_renders(page):
    at = st_testing.AppTest.from_file(str(APP / "streamlit_app.py"), default_timeout=60)
    at.run()
    if page != "overview.py":
        at.switch_page(page)
        at.run()
    assert not at.exception, [e.value for e in at.exception]
    assert at.title


def test_sidebar_names_the_overview():
    source = (APP / "streamlit_app.py").read_text(encoding="utf-8")
    assert 'title="Overview"' in source
