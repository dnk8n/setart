"""The pre-commit hooks and CI check the code with the same ruff."""

import re
import tomllib

from .conftest import ROOT


def test_the_hooks_have_the_ruff_that_ci_has():
    """After ``uv lock --upgrade-package ruff``, its number goes in the hooks as well. Two
    versions may format the same line differently, and no commit would suit both."""
    lock = tomllib.loads((ROOT / "uv.lock").read_text(encoding="utf-8"))
    hooks = (ROOT / ".pre-commit-config.yaml").read_text(encoding="utf-8")
    locked = [package["version"] for package in lock["package"] if package["name"] == "ruff"]
    assert re.findall(r"ruff==([\w.]+)", hooks) == locked
