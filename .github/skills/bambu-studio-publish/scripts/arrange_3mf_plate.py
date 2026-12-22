# /// script
# requires-python = ">=3.11"
# dependencies = ["lxml>=5.0", "numpy>=1.26"]
# ///
"""Pack multi-body lay-flat 3MF plates non-overlapping on Z = 0, centred at (0, 0).

SolidCraft's ``file.export(..., lay_on_print_faces=True)`` drops stacked bodies onto Z = 0
at their assembly XY coordinates, which can overlap on the build plate. This script updates
only the translation terms of each ``<build><item transform="...">`` entry so every body
keeps its exact print-face orientation, sits flat at Z = 0, has at least ``--gap`` mm clearance,
and fits inside ``--build-volume``.

Usage:
    uv run arrange_3mf_plate.py plate.3mf [--output arranged.3mf] [--gap 8.0]
                                [--build-volume 256,256,256]

Exit codes: 0 OK, 1 FAILED (packed plate exceeds build volume), 2 usage error / unreadable 3MF.
"""

from __future__ import annotations

import argparse
import sys
import zipfile
from dataclasses import dataclass
from pathlib import Path

import numpy as np
from lxml import etree

MODEL_PATH = "3D/3dmodel.model"
IDENTITY_TRANSFORM = (1.0, 0.0, 0.0, 0.0, 1.0, 0.0, 0.0, 0.0, 1.0, 0.0, 0.0, 0.0)


@dataclass(frozen=True)
class PlateItem:
    index: int
    object_id: str
    rotation: np.ndarray  # shape (3, 3), row-vector convention p' = p @ R + t
    min_rot: np.ndarray  # shape (3,) min corner of rotated vertices (before translation)
    extents: np.ndarray  # shape (3,) dx, dy, dz


@dataclass(frozen=True)
class ArrangeResult:
    extents_mm: tuple[float, float, float]
    item_count: int
    fits: bool
    build_volume: tuple[float, float, float]


def _parse_transform(attr: str | None) -> tuple[np.ndarray, np.ndarray]:
    vals = [float(v) for v in attr.split()] if attr else list(IDENTITY_TRANSFORM)
    if len(vals) != 12:
        raise ValueError(f"3MF item transform must have 12 numbers, got {len(vals)}")
    rot = np.array(vals[:9], dtype=float).reshape((3, 3))
    trans = np.array(vals[9:], dtype=float)
    return rot, trans


def _format_transform(rot: np.ndarray, trans: np.ndarray) -> str:
    flat = [*rot.reshape(9).tolist(), *trans.tolist()]
    return " ".join(f"{0.0 if abs(v) < 1e-9 else v:.6g}" for v in flat)


def _read_objects(root: etree._Element) -> dict[str, np.ndarray]:
    objects: dict[str, np.ndarray] = {}
    for obj in root.xpath(".//*[local-name()='object']"):
        obj_id = obj.get("id")
        if not obj_id:
            continue
        verts = obj.xpath(".//*[local-name()='vertex']")
        if not verts:
            continue
        coords = np.array(
            [[float(v.get("x", "0")), float(v.get("y", "0")), float(v.get("z", "0"))] for v in verts],
            dtype=float,
        )
        objects[obj_id] = coords
    return objects


def _pack_shelves(
    items: list[PlateItem],
    max_width: float,
    gap: float,
) -> tuple[dict[int, tuple[float, float]], tuple[float, float, float]]:
    ordered = sorted(items, key=lambda it: (-float(it.extents[1]), -float(it.extents[0]), it.index))
    cursor_x = 0.0
    cursor_y = 0.0
    row_depth = 0.0
    max_x = 0.0
    placements: dict[int, tuple[float, float]] = {}

    for it in ordered:
        dx, dy = float(it.extents[0]), float(it.extents[1])
        if cursor_x > 0.0 and cursor_x + dx > max_width:
            cursor_x = 0.0
            cursor_y += row_depth + gap
            row_depth = 0.0
        placements[it.index] = (cursor_x, cursor_y)
        cursor_x += dx + gap
        max_x = max(max_x, cursor_x - gap)
        row_depth = max(row_depth, dy)

    total_y = cursor_y + row_depth
    max_z = max((float(it.extents[2]) for it in items), default=0.0)
    return placements, (max_x, total_y, max_z)


def arrange_3mf(
    input_path: str | Path,
    output_path: str | Path | None = None,
    *,
    gap: float = 8.0,
    build_volume: tuple[float, float, float] = (256.0, 256.0, 256.0),
) -> ArrangeResult:
    src = Path(input_path)
    dst = Path(output_path) if output_path is not None else src
    if gap < 0:
        raise ValueError("--gap must be >= 0")

    with zipfile.ZipFile(src, "r") as zin:
        if MODEL_PATH not in zin.namelist():
            raise ValueError(f"{src}: missing {MODEL_PATH}")
        entries = [(info, zin.read(info.filename)) for info in zin.infolist()]

    model_bytes = next(data for info, data in entries if info.filename == MODEL_PATH)
    root = etree.fromstring(model_bytes)
    objects = _read_objects(root)
    item_elems = root.xpath(".//*[local-name()='build']/*[local-name()='item']")
    if not item_elems:
        raise ValueError(f"{src}: no <build><item> elements found")

    plate_items: list[PlateItem] = []
    for idx, elem in enumerate(item_elems):
        obj_id = elem.get("objectid")
        if not obj_id or obj_id not in objects:
            raise ValueError(f"{src}: item {idx} references unknown mesh objectid={obj_id!r}")
        rot, _ = _parse_transform(elem.get("transform"))
        rotated = objects[obj_id] @ rot
        lo = rotated.min(axis=0)
        hi = rotated.max(axis=0)
        plate_items.append(PlateItem(idx, obj_id, rot, lo, hi - lo))

    placements, (total_x, total_y, max_z) = _pack_shelves(plate_items, build_volume[0], gap)
    fits = total_x <= build_volume[0] and total_y <= build_volume[1] and max_z <= build_volume[2]
    result = ArrangeResult(
        extents_mm=(round(total_x, 2), round(total_y, 2), round(max_z, 2)),
        item_count=len(plate_items),
        fits=fits,
        build_volume=build_volume,
    )
    if not fits:
        return result

    offset_x = -total_x / 2.0
    offset_y = -total_y / 2.0
    for it in plate_items:
        px, py = placements[it.index]
        target_min = np.array([offset_x + px, offset_y + py, 0.0], dtype=float)
        trans = target_min - it.min_rot
        item_elems[it.index].set("transform", _format_transform(it.rotation, trans))

    new_model = etree.tostring(root, xml_declaration=True, encoding="UTF-8")
    tmp = dst.with_suffix(dst.suffix + ".tmp")
    with zipfile.ZipFile(tmp, "w", compression=zipfile.ZIP_DEFLATED) as zout:
        for info, data in entries:
            zout.writestr(info, new_model if info.filename == MODEL_PATH else data)
    tmp.replace(dst)
    return result


def parse_args(argv: list[str] | None) -> argparse.Namespace:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("file", help="input 3MF file")
    ap.add_argument("-o", "--output", help="output 3MF path (default: update input in place)")
    ap.add_argument("--gap", type=float, default=8.0, help="minimum XY gap between parts in mm")
    ap.add_argument(
        "--build-volume",
        default="256,256,256",
        help="printer build volume X,Y,Z in mm (default: 256,256,256)",
    )
    return ap.parse_args(argv)


def main(argv: list[str] | None = None) -> int:
    args = parse_args(argv)
    try:
        parts = [float(v) for v in args.build_volume.split(",")]
        if len(parts) != 3:
            raise ValueError("--build-volume needs three values X,Y,Z")
        bv = (parts[0], parts[1], parts[2])
        res = arrange_3mf(args.file, args.output, gap=args.gap, build_volume=bv)
    except Exception as err:
        print(f"usage error: {err}", file=sys.stderr)
        return 2

    status = "OK" if res.fits else "FAILED (exceeds build volume)"
    ex, ey, ez = res.extents_mm
    bx, by, bz = res.build_volume
    print(
        f"{Path(args.file).name}: {res.item_count} item(s) -> "
        f"{ex:.2f} x {ey:.2f} x {ez:.2f} mm (limit {bx:g} x {by:g} x {bz:g} mm) {status}"
    )
    return 0 if res.fits else 1


if __name__ == "__main__":
    sys.exit(main())
