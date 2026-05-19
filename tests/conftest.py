"""Pytest configuration — load TeslaMate modules without Home Assistant."""

import importlib.util
import sys
import types
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
COMPONENT = ROOT / "custom_components" / "teslamate"


def _ensure_package() -> None:
    """Register teslamate package without loading __init__.py."""
    if "teslamate" not in sys.modules:
        pkg = types.ModuleType("teslamate")
        pkg.__path__ = [str(COMPONENT)]
        sys.modules["teslamate"] = pkg


def _load_module(name: str, filename: str):
    """Load a submodule from the integration directory."""
    _ensure_package()
    full_name = f"teslamate.{name}"
    if full_name in sys.modules:
        return sys.modules[full_name]

    path = COMPONENT / filename
    spec = importlib.util.spec_from_file_location(full_name, path)
    module = importlib.util.module_from_spec(spec)
    sys.modules[full_name] = module
    assert spec.loader is not None
    spec.loader.exec_module(module)
    return module


# Pre-load modules used by tests (no homeassistant dependency)
_load_module("const", "const.py")
_load_module("models", "models.py")
_load_module("helpers", "helpers.py")
