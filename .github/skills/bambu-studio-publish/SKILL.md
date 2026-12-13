---
name: bambu-studio-publish
description: Validate exported meshes, swap updated parts into Bambu Studio 3MF projects, run CLI slices, and package MakerWorld releases for Bambu Lab P2S. Use when gating exported STL/3MF files, updating a Bambu Studio project, or preparing a MakerWorld listing.
---

# Bambu Studio & MakerWorld Publish

Final verification, Bambu Studio `.3mf` project packaging, and MakerWorld release checklist for **Bambu Lab P2S (`256 × 256 × 256 mm`)**.

## Step 1 — Independent Mesh Gate

Run [`scripts/check_mesh.py`](scripts/check_mesh.py) on exported `.stl` / `.3mf` files (default P2S volume `256,256,256`):

```bash
uv run scripts/check_mesh.py exports/*.3mf --build-volume 256,256,256 --report exports/print_report.txt
uv run scripts/check_mesh.py exports/part.stl --brep-volume-cm3 12.5 --json
```

| Finding | Severity | Meaning |
|---|---|---|
| `watertight`, `winding_consistent`, `bodies`, `on_bed`, `positive_volume` | error | Slicer-breaking mesh or wrong print orientation |
| `volume_vs_brep` (> 0.01 %), `build_volume` | error | Coarse tessellation or exceeds P2S build volume |
| `triangles` (> 2 M), `degenerate_faces`, `xy_centred` | warning | Slow slicing or off-center bed placement |
| `overhang_area` | info | Inspect location (tiny hole peaks are acceptable) |

Exit codes: `0` OK, `1` FAILED, `2` usage/unreadable input.

**Completion criterion:** Every printable file exits `0` (`OK`) with zero error-severity findings.

## Step 2 — Update Existing Bambu Studio `.3mf` Project *(conditional)*

When iterating a design that already has a tuned Bambu Studio `.3mf` project, swap meshes in place via [`scripts/update_3mf_project.py`](scripts/update_3mf_project.py) to keep P2S printer profiles, AMS filament slots, plates, and modifiers intact while stripping stale G-code:

```bash
uv run scripts/update_3mf_project.py project.3mf --list
uv run scripts/update_3mf_project.py project.3mf project_v2.3mf --replace "Object name=exports/part.stl"
```

## Step 3 — CLI Slice Check *(conditional)*

To verify slice time, filament grams, and zero-support slicing from the command line (including Windows Bambu Studio from WSL), read [`references/slicer-cli.md`](references/slicer-cli.md). Record slicer version, layer count, estimated time, and filament weight. Send a job to a printer only when explicitly asked.

## Step 4 — MakerWorld Release Kit

Package the release handoff with:

- **Print profile:** Printer (`Bambu Lab P2S`), nozzle (`0.4 mm`), layer height (`0.20 mm` / `0.16 mm`), wall loops, infill pattern/%, supports (`disabled`), brim (`none` or per-part note).
- **Filament BOM:** Official Bambu Lab filament line, color name, product code (e.g., `PETG HF Cream 33401`), and per-plate weight estimate.
- **Hardware & assembly:** Fasteners/screws, break-away fin removal, snap-fit/clip orientation, and step-by-step assembly order.
- **Cover media & honest status:** GPU path-traced studio render (or real print photos) and explicit status label — keep **"slice checked"** strictly separate from **"physically printed / fit-tested"**.

**Completion criterion:** Mesh gate passes (`0`), updated `.3mf` (if applicable) preserves project presets with stale G-code dropped, and the release kit states profile, filament BOM, assembly steps, and verified test status.
