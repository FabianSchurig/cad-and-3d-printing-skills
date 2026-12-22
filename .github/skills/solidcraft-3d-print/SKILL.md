---
name: solidcraft-3d-print
description: Support-free parametric 3D-print CAD workflow in SolidCraft. Use when designing new 3D-printable parts from ideas, multi-view concept images, or measurements, iterating DfAM mechanics (snap-fits, clearances, overhangs), or rendering and exporting lay-flat 3MF/STEP files via solidcraft-mcp.
---

# SolidCraft 3D-Print Workflow

A stage-gated workflow for **support-free**, **watertight** parametric 3D models built live in SolidCraft via `solidcraft-mcp`.

Before your first SolidCraft call, read [`references/solidcraft-mcp.md`](references/solidcraft-mcp.md) for verified command IDs, plane sign rules, and the WSL export path bridge.

## Step 0 — Concept & Multi-View Reference Images *(conditional)*

When starting from a design idea without existing reference photos, read [`references/concept-views.md`](references/concept-views.md), generate a hero concept image plus aligned orthographic multi-view sheets (front, side, top, back), and confirm the visual direction before planning dimensions.

## Step 1 — Spec, Filament Palette & Physical Envelope

Inspect all inputs (concept views, photos, caliper measurements, printer build volume, filaments, mounting hardware) and write a concise build plan before creating geometry.

- Record each key dimension's source (`measured`, `datasheet`, `derived`, or `assumed`) — label assumptions explicitly.
- When extending an existing design family, inspect the companion `.sc` archive (`document.json` inside the ZIP) to copy exact flute pitches, rib heights, wall thicknesses, and snap-detent styles instead of eyeballing photos.
- Read [`references/bambu-p2s-filaments.md`](references/bambu-p2s-filaments.md) when selecting Bambu Lab P2S build limits, PETG HF / PLA / PETG-CF settings, or official Bambu filament colors.
- Split multi-color or overhanging assemblies into separate bodies, assigning each body a flat build-plate face (`body.print_face`) that keeps overhangs `≤ 43°` and aligns layer lines with load paths.
- Trace the full 3D **envelope** of every mated real-world object (phone, cable + bend radius + connector, hook load, screw head, wall clearance) across all three axes before placing any cutout or socket.
- Run a quick **Pre-Build Kinematics Check** before writing CAD geometry (details in [`references/dfam-patterns.md`](references/dfam-patterns.md)):
  - Tapered dovetails narrow at the **top** and widen at the **bottom** so gravity wedges the mount tighter, with coplanar rear wall contact (`Y = 0`).
  - Pegboard hooks respect effective pill-slot chord height (e.g., IKEA SKÅDIS `11.96 mm` at `4.6 mm` width, not `15.0 mm`) and include an XY-grain anti-lift lock peg trapped behind the main body.
  - Split cantilever snap-tenons have a center flex-relief slot `≥ 2 × δ_per_arm + 0.5 mm`, bending strain `≤ 2%`, and use compliant **PETG HF** (never PETG-CF / PLA Matte).
- Align visual grain (flutes, ribs, reveals, corner radii) across adjacent bodies so neighboring features share pitch and clear each other cleanly.
- Get user sign-off on open design forks (aesthetic variants, mounting style, accessory modularity) before modeling.

**Completion criterion:** Every body fits the build volume, has a declared flat print face, distinguishes measured vs. assumed dimensions, accounts for every mated object's 3D clearance **envelope**, and has user approval on the build plan.

## Step 2 — Stage-Gated SolidCraft Build

Read [`references/dfam-patterns.md`](references/dfam-patterns.md) when designing clearances, fastener holes, `≤ 43°` ramps, bridges, snap-fits, or blanking plugs.

1. Declare shared driving parameters (`parameters.add`) **only** for dimensions actually wired into expressions (avoid unused `used_by = 0` clutter; custom `plane.origin` takes numeric floats).
2. Run sequential SolidCraft mutations through [`scripts/sc_mcp.py`](scripts/sc_mcp.py) (or native `solidcraft-mcp` `batch` grouped per sub-assembly) so every command commits before the next begins.
3. Look up any unlisted command with `find_commands {"query": "...", "detail": true}` before calling it.
4. Build **one body or logical sub-assembly per stage**. After every stage — and after every user revision — run the **Stage Gate**:
   - `inspect.interference {}` → `count: 0` across all active bodies (and `inspect.clearance` on sliding joints).
   - `inspect.overhang.report {"body": "<name>", "direction": [<print_normal>], "angle": 45}` → `0` unsupported planar faces along that body's build axis.
   - Capture multi-angle `screenshot` views and inspect them visually for aesthetic, ergonomic, and physical-path flaws quantitative checks miss.

**Completion criterion:** Every required body is closed, `inspect.interference` returns `count: 0`, every body passes `inspect.overhang.report` along its print direction, and inspected screenshots confirm form and fit.

## Step 3 — DfAM Polish & Alternate Parts

- Soften exposed edges with fillets (`R ≥ 1.0 mm` rims, `R ≥ 5.0 mm` tray/frame corners) and apply **full-perimeter `0.30 mm` bed chamfers** by querying bed-plane edges via `body_topology` (single-edge `tangent_chain` stops at `90°` corners). Verify every printable wall meets the minimum wall floor in [`references/dfam-patterns.md`](references/dfam-patterns.md).
- For interchangeable accessories (sized clips, flush blanking plugs), verify `inspect.interference` = `0` **in-place** inside their sockets first, capture close-up seam screenshots, then park alternates cleanly beside the assembly via a reversible `solid.move` so the full multi-body file stays interference-free.
- Tag every body's flat print face (`body.print_face`) and confirm `body.print_faces` returns `all_set: true`.
- Run `inspect.parameter_sweep` **individually** (never batch multiple sweeps together) with `steps: 2`–`4` (`from`/`to` as plain JSON numbers) on primary driving dimensions to confirm `failed: 0` and `sketches_flipped: 0`.

**Completion criterion:** Every body has `body.print_face` set (`all_set: true`), `inspect.interference` = `0` for both installed and parked states, minimum walls are `≥ 0.90 mm`, and parametric sweeps rebuild with zero failures.

## Step 4 — Studio GPU Render *(conditional)*

When producing a photorealistic product render or MakerWorld cover image, read [`references/gpu-render.md`](references/gpu-render.md) and apply the filament PBR values from [`references/bambu-p2s-filaments.md`](references/bambu-p2s-filaments.md).

## Step 5 — Watertight Export & Handoff

1. Export via `file.save` (`.sc`) and `file.export` (`.step`, all-parts lay-flat `.3mf`, and per-plate / per-variant lay-flat `.3mf` with `quality: "fine"`, `lay_on_print_faces: true`) using the allowed Windows temp staging folder on WSL, then copy into the design's `exports/` folder.
2. Confirm every `.3mf` export lists all expected bodies in `print_faces` and emits **zero non-manifold warnings**.
3. Hand off to `bambu-studio-publish` to auto-arrange multi-body `.3mf` plates (`lay_on_print_faces: true` drops stacked bodies onto `Z = 0` at their assembly XY positions), gate meshes (`check_mesh.py`), and package the MakerWorld release.

**Completion criterion:** `.sc`, `.step`, combined `.3mf`, and per-plate `.3mf` files exist in the workspace export folder with `0` non-manifold warnings and every body laid flat at `Z = 0`.
