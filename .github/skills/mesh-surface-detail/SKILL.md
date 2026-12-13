---
name: mesh-surface-detail
description: Wrap raised or engraved bitmap logos and artwork onto curved cylinders or cones as a watertight mesh union.
disable-model-invocation: true
---

# Mesh Surface Detail

Keep the SolidCraft B-Rep body as the source of truth and add dense curved artwork at mesh-prep time (fast, exact boolean union via `manifold3d`).

## Choose the Technique

| Detail | Technique |
|---|---|
| Logo, text, single artwork on a cylinder or cone | Vector relief: trace → extrude → wrap → union ([`scripts/vector_relief.py`](scripts/vector_relief.py)) |
| Repeating texture (knurl, leather, grip) over a large area | Displacement map along vertex normals (e.g. [BumpMesh](https://github.com/CNCKitchen/stlTexturizer), external AGPL tool) |
| Simple lettering on a flat face | Native SolidCraft sketch text extrude |

## Vector Relief on a Cylinder or Cone

```bash
uv run scripts/vector_relief.py art.png --surface-z 0,60 --surface-r 30,27 --art-z 10,50 \
    --angle 270 --height 1.0 --sink 0.4 --union out/body.stl -o out/body_with_relief.stl
```

- Dark pixels are raised (`--invert` for light artwork); `--angle 270` centers artwork on the `-Y` face.
- `--sink` overlaps the relief into the wall for a watertight union (keep below wall thickness).
- Respect `--min-feature-mm` (`0.8–0.9 mm`, 2 extrusion widths); thicken thin artwork strokes before wrapping.
- Gate the merged mesh with `bambu-studio-publish`'s `check_mesh.py`: single body, watertight, triangle count `≤ 2 M`, no downward-facing relief overhangs.
