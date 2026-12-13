"""Shared fixtures: load skill scripts by path and build synthetic test meshes with planted defects."""

from __future__ import annotations

import importlib.util
import sys
from pathlib import Path
from types import ModuleType

import pytest

ROOT = Path(__file__).resolve().parents[1]
SKILLS = ROOT / ".github" / "skills"


def _load(path: Path) -> ModuleType:
    spec = importlib.util.spec_from_file_location(path.stem, path)
    assert spec and spec.loader
    module = importlib.util.module_from_spec(spec)
    sys.modules[path.stem] = module  # dataclasses resolve annotations through sys.modules
    spec.loader.exec_module(module)
    return module


def load_script(rel: str) -> ModuleType:
    """Import a skill script (skills are not a package; scripts must stay standalone)."""
    return _load(SKILLS / rel)


def load_tool(name: str) -> ModuleType:
    return _load(ROOT / "tools" / name)


@pytest.fixture(scope="session")
def parts(tmp_path_factory: pytest.TempPathFactory) -> dict[str, Path]:
    """Reference STL meshes built with trimesh + manifold3d: one good part and planted defects."""
    import trimesh

    out = tmp_path_factory.mktemp("parts")

    # 40 x 20 x 10 mm plate resting on z = 0 with a vertical Ø3.2 mm M3 bore
    box = trimesh.creation.box(bounds=[[-20.0, -10.0, 0.0], [20.0, 10.0, 10.0]])
    bore = trimesh.creation.cylinder(radius=1.6, height=12.0, sections=64)
    bore.apply_translation([0.0, 0.0, 5.0])
    plate = box.difference(bore, engine="manifold")

    two = trimesh.util.concatenate(
        [
            trimesh.creation.box(bounds=[[-5.0, -5.0, 0.0], [5.0, 5.0, 10.0]]),
            trimesh.creation.box(bounds=[[25.0, -5.0, 0.0], [35.0, 5.0, 10.0]]),
        ]
    )
    floating = trimesh.creation.box(bounds=[[-5.0, -5.0, 3.0], [5.0, 5.0, 13.0]])

    files: dict[str, Path] = {}
    for name, mesh in (("plate", plate), ("two", two), ("floating", floating)):
        files[name] = out / f"{name}.stl"
        mesh.export(files[name])

    broken = plate.copy()
    broken.update_faces(list(range(len(broken.faces) - 2)))  # delete two faces: non-watertight
    files["open"] = out / "open.stl"
    broken.export(files["open"])
    return files
