# SolidCraft MCP & Geometry Reference

## Synchronous Session Rule

Piped JSON-RPC calls over stdio run concurrently in `solidcraft-cli.exe mcp` if written all at once. Use [`../scripts/sc_mcp.py`](../scripts/sc_mcp.py) (`call_mcp`), which waits for each response ID before sending the next request, guaranteeing strictly ordered CAD mutations.

Always pass `call_command` arguments as `{"id": "<command.id>", "params": {...}}`.

## Sketch Plane & Camera Axis Conventions

| Plane | Sketch `+x` | Sketch `+y` | Extrude `+distance` | Watch-out |
|---|---|---|---|---|
| `XY` | `+X` | `+Y` | `+Z` | Standard top-down |
| `XZ` | `+X` | **`-Z`** | `+Y` | **Sketch `y = -Z`** — negate all Z coordinates! |
| `YZ` | `+Y` | `+Z` | `+X` | Standard side profile |

- **Front-facing models (`+Y` front, `+Z` up):** Looking at the front toward `-Y`, **user-right is `-X`** and **user-left is `+X`**.
- **Camera yaw (`view.apply`):** Horizontal view ray is `[-sin(yaw), -cos(yaw)]`.
  - Front straight-on (`+Y` face): `yaw = 3.14159`
  - Front 3/4 hero: `yaw = -2.48, pitch = 0.34`
  - Rear 3/4: `yaw = 0.65, pitch = 0.35`

## Verified Command Cheatsheet

Look up any unlisted command via `find_commands {"query": "<term>", "detail": true}` before calling it.

| Task | Exact Command ID | Key Params / Notes |
|---|---|---|
| Full design state & timeline | `inspect_design` *(MCP tool)* | Returns `bodies`, `params`, `sketches`, `timeline` |
| Feature details & auto-params | `timeline.inspect` | `{"feature": <id\|name>}` — reveals generated `dXX` param names |
| Sketch points & curves | `sketch.inspect` | `{"sketch": <id\|name>}` |
| Create sketch | `sketch.create` | `{"plane": "XY"\|{"origin":[x,y,z],"x_dir":[...],"y_dir":[...]}, "name": "..."}` |
| Draw geometry | `sketch.rectangle.two_point`, `sketch.line`, `sketch.circle.center`, `sketch.arc.three_point`, `sketch.arc.center_point`, `sketch.slot.center_to_center` | `sketch.circle` does not exist — use `sketch.circle.center`; `sketch.line` accepts closed `points` loops `[[x0,y0],...,[x0,y0]]` |
| Edit sketch points in place | `sketch.move_points` | `{"sketch": <id>, "moves": [{"point": "p1", "to": [x, y]}]}` |
| Edit parameters atomically | `parameters.change` | `{"changes": {"d90": "22.0 mm", "W": "232 mm"}}` |
| Edit feature in place | `timeline.redefine` | `{"feature": <id>, "command": "...", "params": {...}}` |
| Extrude / Cut / Join | `solid.extrude` | `{"distance": "5 mm", "operation": "new"\|"join"\|"cut", "targets": ["Body"], "body_name": "..."}` |
| Revolve (grooves / ribs) | `solid.revolve` | `{"sketch": "...", "axis": {"origin": [...], "dir": [...]}, "angle": "180 deg", "symmetric": true, "operation": "cut"\|"join"}` |
| Loft | `solid.loft` | `2` sections = ruled planar; `3` = smooth parabola; `4+` = cubic spline (can overshoot!) |
| Query body faces & edges | `body_topology` *(MCP tool)* | `{"body": "Name", "edges": {"min_length": 0.5}}` — filter bed-plane edges for full-perimeter chamfers |
| Reversible body move | `solid.move` | `{"bodies": ["Name"], "translate": [dx, dy, dz], "name": "..."}` |
| Show / hide bodies | `browser.visibility` | `{"visible": true\|false, "items": ["BodyA", "BodyB"]}` |
| Camera positioning | `view.apply` | `{"camera": {"target":[x,y,z], "distance":400, "yaw":..., "pitch":...}}` |
| Render settings | `render.settings.set` | **`fov` is in radians** (e.g., `0.6109` for `35°`); if `gpu_path` is unavailable, fall back to `screenshot` (`source: "model", grid: false, axes: false, width: 1920, height: 1440`) |
| Assign PBR appearance | `appearance.assign` | `{"bodies": [...], "name": "...", "color": "#hex", "opacity": 1.0, "pbr": {"roughness":0.4,"metallic":0,"dielectric_ior":1.56}}` |
| Tag flat print face | `body.print_face` | `{"body": "Name", "point": [x, y, z]}` (verify all via `body.print_faces {}`) |
| Interference & clearance | `inspect.interference`, `inspect.clearance` | `{}` (all bodies) or `{"bodies": ["A", "B"]}` |
| Overhang audit | `inspect.overhang.report` | `{"body": "Name", "direction": [0,0,1], "angle": 45}` (`direction` = build-up vector, not `up`) |
| Parametric stability sweep | `inspect.parameter_sweep` | `{"parameter": "W", "from": 220, "to": 248, "steps": 3}` (**plain numbers**; run one sweep per call to avoid 3-min MCP timeout) |
| Save `.sc` design | `file.save` | `{"path": "...", "overwrite": true}` |
| Export `.step` / `.3mf` | `file.export` | `{"path": "...", "format": "3mf"\|"step", "bodies": [...], "quality": "fine", "lay_on_print_faces": true}` |

## Practical Geometry & Session Pitfalls

- **Full-perimeter `0.30 mm` bed chamfers:** A single edge pick with `tangent_chain: true` stops at `90°` corners, leaving 3 of 4 edges unchamfered. Query `body_topology` (`edges: {min_length: 0.5}`), filter edges whose `start`, `mid`, and `end` lie on the print-bed plane, and pass that `{body, index}` list with `tangent_chain: true` (skip edges where a `≤ 43°` ramp already meets the bed).
- **Multi-loop `solid.extrude(..., operation: "new")`:** Extruding `N` disconnected sketch loops creates `Name`, `Name (2)`, ..., `Name (N)`. Pass all `N` body names into subsequent `combine` / `intersect` steps.
- **Zero dead user parameters:** Only declare `parameters.add` for values actually wired into sketch/feature expressions (`used_by > 0`). Remember custom sketch `plane.origin` requires numeric floats, not parameter strings.
- **Batching vs. `parameter_sweep` timeouts:** Group logical sub-assembly commands into one native `solidcraft-mcp` `batch` call, but **never** batch multiple `inspect.parameter_sweep` calls together — each sweep runs `N` full B-rep rebuilds and can hit the 3-minute MCP timeout. Run sweeps individually with `steps: 2`–`4`.
- **Inspecting companion `.sc` files:** A `.sc` file is a standard ZIP archive containing `document.json`; inspect it directly to extract exact pitches, wall thicknesses, and feature dimensions from an earlier project in the same design family.

## WSL → Windows Export Path Bridge

When running `solidcraft-cli.exe` from WSL, SolidCraft rejects `\\wsl.localhost\...` UNC paths.

1. Stage saves and exports in the allowed local Windows temp folder — either `C:\Users\<win_user>\AppData\Local\Temp\solidcraft-exports\` (when passing `allow_paths` to `call_mcp`) or the server's own `C:\Users\<win_user>\AppData\Local\Temp\solidcraft-mcp-*\` directory when using native `solidcraft-mcp`.
2. Pass `allow_paths=[r"C:\Users\<win_user>\AppData\Local\Temp\solidcraft-exports"]` to `call_mcp` (adds `--allow-path`).
3. Copy exported files from `/mnt/c/Users/<win_user>/AppData/Local/Temp/...` into `/home/<user>/<project>/exports/`.
