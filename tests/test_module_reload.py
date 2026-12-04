"""Regression test for an error seen on Streamlit Community Cloud after an update:

    AttributeError: 'NoneType' object has no attribute '__dict__'   (inside dataclasses)

When the online app pulls new code, Streamlit briefly removes changed modules from sys.modules.
A dataclass in a module that uses `from __future__ import annotations` then fails to build, because
dataclasses looks the module up in sys.modules. Every SmartInbox module must load even when it is
not registered there.
"""

import importlib.util
from pathlib import Path

import pytest

PACKAGE = Path(__file__).resolve().parent.parent / "smartinbox"


@pytest.mark.parametrize("path", sorted(PACKAGE.glob("*.py")), ids=lambda p: p.stem)
def test_module_loads_when_missing_from_sys_modules(path):
    spec = importlib.util.spec_from_file_location(f"unregistered_{path.stem}", path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)  # deliberately NOT added to sys.modules


def test_dataclass_modules_do_not_postpone_annotations():
    for path in PACKAGE.glob("*.py"):
        text = path.read_text(encoding="utf-8")
        if "@dataclass" in text:
            assert "from __future__ import annotations" not in text, path.name
