---
name: solidcraft-3d-print
description: Support-free parametric 3D-print CAD workflow in SolidCraft. Use when modeling 3D-printable parts from specs or reference photos, iterating DfAM mechanics (snap-fits, clearances, overhangs), or rendering and exporting lay-flat 3MF/STEP files via solidcraft-mcp.
---

# SolidCraft 3D-Print Workflow

A stage-gated workflow for **support-free**, **watertight** parametric 3D models built live in SolidCraft via `solidcraft-mcp`.

Before your first SolidCraft call, read [`references/solidcraft-mcp.md`](references/solidcraft-mcp.md) for verified command IDs, plane sign rules, and the WSL export path bridge.

## Step 1 — Spec & Physical Envelope

Inspect all user inputs (reference images, printer build volume, filaments, mounting hardware, mated objects) and write a concise build plan before creating geometry.

- Split multi-color or overhanging assemblies into separate bodies, assigning each body a flat build-plate face (`body.print_face`) that keeps overhangs `≤ 43°` and aligns layer lines with load paths.
- Trace the full 3D **envelope** of every mated real-world object (phone, cable + bend radius + connector, hook load, screw head, wall clearance) across all three axes before placing any cutout or socket.
- Align visual grain (flutes, ribs, reveals, corner radii) across adjacent bodies so neighboring features share pitch and clear each other cleanly.
- Present open design forks (aesthetic variants, mounting style, accessory modularity) for user sign-off before modeling.

**Completion criterion:** Every body's print footprint fits the target build volume, every body has a declared flat print face, every mated object's 3D clearance **envelope** is accounted for numerically, and user-facing design forks are resolved.

## Step 2 — Connect & Stage-Gated Build

Read [`references/dfam-patterns.md`](references/dfam-patterns.md) when designing mating clearances, `≤ 43°` ramps, bridges, snap-fits, or blanking plugs.

1. Declare shared driving parameters (`parameters.add`) for overall dimensions, wall thicknesses, fit clearances, and pattern pitches before sketching.
2. Run sequential SolidCraft mutations through [`scripts/sc_mcp.py`](scripts/sc_mcp.py) so every command commits before the next begins.
3. Look up any unlisted command with `find_commands {"query": "...", "detail": true}` before calling it.
4. Build **one body or logical sub-assembly per stage**. After every stage — and after every user revision — run the **Stage Gate**:
   - `inspect.interference {}` → `count: 0` across all active bodies.
   - `inspect.overhang.report {"body": "<name>", "direction": [<print_normal>], "angle": 45}` → `0` unsupported planar faces along that body's build axis.
   - Capture multi-angle `screenshot` views and inspect them visually for aesthetic, ergonomic, and physical-path flaws quantitative checks miss.

**Completion criterion:** Every required body is closed, `inspect.interference` returns `count: 0`, every body passes `inspect.overhang.report` along its print direction, and inspected screenshots confirm the intended form and fit.

## Step 3 — DfAM Polish & Alternate Parts

- Soften exposed edges with fillets (`R ≥ 1.0 mm` rims, `R ≥ 5.0 mm` tray/frame corners) and verify all printable walls meet the minimum wall floor in [`references/dfam-patterns.md`](references/dfam-patterns.md).
- When the design includes interchangeable accessories (sized clips, blanking plugs), verify `inspect.interference` = `0` **in-place** inside their sockets first, capture close-up seam screenshots, then park alternates cleanly beside the assembly via a reversible `solid.move` so the full multi-body file stays interference-free.
- Tag every body's flat print face with `body.print_face` and confirm `body.print_faces` returns `all_set: true`.
- Run `inspect.parameter_sweep` on primary driving dimensions (`from`/`to` as plain numbers) to confirm `failed: 0` and `sketches_flipped: 0`.

**Completion criterion:** Every body has `body.print_face` set (`all_set: true`), `inspect.interference` = `0` both for parked alternates and installed configurations, minimum walls are `≥ 0.90 mm`, and parametric sweeps rebuild with zero failures.

## Step 4 — Studio GPU Render *(conditional)*

Only when the user asks for a photorealistic product render or studio lighting, read [`references/gpu-render.md`](references/gpu-render.md) and execute its exact setup and async wait sequence.

## Step 5 — Watertight Export & Handoff

1. Export via `file.save` (`.sc`) and `file.export` (`.step`, all-parts lay-flat `.3mf`, and per-plate / per-variant lay-flat `.3mf` with `quality: "fine"`, `lay_on_print_faces: true`) using the Windows temp staging folder on WSL, then copy into the workspace's `exports/` directory.
2. Confirm every `.3mf` export lists all expected bodies in `print_faces` and emits **zero non-manifold warnings**.
3. Report results with clickable `file://` links and concrete slicer settings (layer height, nozzle, supports disabled, wall loops, infill, and assembly order).

**Completion criterion:** `.sc`, `.step`, combined `.3mf`, and per-plate `.3mf` files exist in the workspace export folder with `0` non-manifold warnings, every body laid flat at `Z = 0`, and slicer settings stated.
