import zipfile

import numpy as np
import trimesh
from conftest import load_script

arr = load_script("bambu-studio-publish/scripts/arrange_3mf_plate.py")
cm = load_script("bambu-studio-publish/scripts/check_mesh.py")


def _make_overlapping_3mf(path, boxes):
    scene = trimesh.Scene()
    for i, (extents, offset) in enumerate(boxes):
        mesh = trimesh.creation.box(extents=extents)
        mesh.apply_translation(offset)
        scene.add_geometry(mesh, node_name=f"part_{i}")
    scene.export(path)


def test_arrange_packs_overlapping_items_and_passes_mesh_gate(tmp_path):
    src = tmp_path / "stacked.3mf"
    dst = tmp_path / "arranged.3mf"
    _make_overlapping_3mf(
        src,
        [
            ([40, 30, 10], [0, 0, 5]),
            ([40, 30, 15], [0, 0, 20]),  # overlaps first in XY and floats in Z
            ([30, 20, 8], [5, 5, 40]),
        ],
    )
    assert arr.main([str(src), "-o", str(dst), "--gap", "8", "--build-volume", "256,256,256"]) == 0
    report = cm.check(dst, build_volume=[256, 256, 256], allow_multi_body=True)
    assert report.ok, cm.render(report)
    mesh = trimesh.load(dst, force="mesh")
    lo, hi = mesh.bounds
    assert abs(lo[2]) < 1e-4
    assert np.hypot(*((lo[:2] + hi[:2]) / 2)) < 0.05
    # Verify individual bodies do not overlap in XY
    bodies = mesh.split(only_watertight=False)
    assert len(bodies) == 3
    for i in range(len(bodies)):
        for j in range(i + 1, len(bodies)):
            a_lo, a_hi = bodies[i].bounds
            b_lo, b_hi = bodies[j].bounds
            sep_x = a_hi[0] <= b_lo[0] + 1e-3 or b_hi[0] <= a_lo[0] + 1e-3
            sep_y = a_hi[1] <= b_lo[1] + 1e-3 or b_hi[1] <= a_lo[1] + 1e-3
            assert sep_x or sep_y


def test_arrange_wraps_shelves_and_updates_in_place(tmp_path):
    src = tmp_path / "wrap.3mf"
    _make_overlapping_3mf(
        src,
        [
            ([60, 40, 10], [0, 0, 10]),
            ([60, 40, 10], [0, 0, 30]),
            ([60, 40, 10], [0, 0, 50]),
        ],
    )
    res = arr.arrange_3mf(src, gap=10.0, build_volume=(140.0, 140.0, 50.0))
    assert res.fits
    assert res.item_count == 3
    assert res.extents_mm == (130.0, 90.0, 10.0)


def test_arrange_overflow_returns_1_without_overwriting(tmp_path):
    src = tmp_path / "big.3mf"
    _make_overlapping_3mf(src, [([100, 100, 20], [0, 0, 10]), ([100, 100, 20], [0, 0, 40])])
    before = src.read_bytes()
    assert arr.main([str(src), "--build-volume", "120,120,50"]) == 1
    assert src.read_bytes() == before


def test_arrange_usage_and_invalid_inputs_return_2(tmp_path):
    src = tmp_path / "ok.3mf"
    _make_overlapping_3mf(src, [([10, 10, 10], [0, 0, 5])])
    assert arr.main([str(src), "--build-volume", "1,2"]) == 2
    assert arr.main([str(src), "--gap", "-1"]) == 2

    empty_zip = tmp_path / "empty.3mf"
    with zipfile.ZipFile(empty_zip, "w") as zf:
        zf.writestr("other.txt", "hello")
    assert arr.main([str(empty_zip)]) == 2

    no_items = tmp_path / "no_items.3mf"
    with zipfile.ZipFile(no_items, "w") as zf:
        zf.writestr(
            arr.MODEL_PATH,
            '<?xml version="1.0"?><model xmlns="http://schemas.microsoft.com/3dmanufacturing/core/2015/02">'
            "<resources/><build/></model>",
        )
    assert arr.main([str(no_items)]) == 2

    bad_ref = tmp_path / "bad_ref.3mf"
    with zipfile.ZipFile(bad_ref, "w") as zf:
        zf.writestr(
            arr.MODEL_PATH,
            '<?xml version="1.0"?><model xmlns="http://schemas.microsoft.com/3dmanufacturing/core/2015/02">'
            '<resources/><build><item objectid="99"/></build></model>',
        )
    assert arr.main([str(bad_ref)]) == 2

    bad_tf = tmp_path / "bad_tf.3mf"
    with zipfile.ZipFile(bad_tf, "w") as zf:
        zf.writestr(
            arr.MODEL_PATH,
            '<?xml version="1.0"?><model xmlns="http://schemas.microsoft.com/3dmanufacturing/core/2015/02">'
            '<resources><object id="1"><mesh><vertices><vertex x="0" y="0" z="0"/></vertices></mesh></object>'
            '</resources><build><item objectid="1" transform="1 2 3"/></build></model>',
        )
    assert arr.main([str(bad_tf)]) == 2
