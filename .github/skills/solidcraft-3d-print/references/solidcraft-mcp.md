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
| Draw geometry | `sketch.rectangle.two_point`, `sketch.line`, `sketch.circle` | `points` accepts closed loop `[[x0,y0],...,[x0,y0]]` |
| Edit sketch points in place | `sketch.move_points` | `{"sketch": <id>, "moves": [{"point": "p1", "to": [x, y]}]}` |
| Edit parameters atomically | `parameters.change` | `{"changes": {"d90": "22.0 mm", "W": "232 mm"}}` |
| Edit feature in place | `timeline.redefine` | `{"feature": <id>, "command": "...", "params": {...}}` |
| Extrude / Cut / Join | `solid.extrude` | `{"distance": "5 mm", "operation": "new"\|"join"\|"cut", "targets": ["Body"], "body_name": "..."}` |
| Reversible body move | `solid.move` | `{"bodies": ["Name"], "translate": [dx, dy, dz], "name": "..."}` |
| Show / hide bodies | `browser.visibility` | `{"visible": true\|false, "items": ["BodyA", "BodyB"]}` |
| Camera positioning | `view.apply` | `{"camera": {"target":[x,y,z], "distance":400, "yaw":..., "pitch":...}}` |
| Assign PBR appearance | `appearance.assign` | `{"bodies": [...], "name": "...", "color": "#hex", "opacity": 1.0, "pbr": {"roughness":0.4,"metallic":0,"dielectric_ior":1.56}}` |
| Tag flat print face | `body.print_face` | `{"body": "Name", "point": [x, y, z]}` (verify all via `body.print_faces {}`) |
| Interference check | `inspect.interference` | `{}` (all bodies) or `{"bodies": ["A", "B"]}` |
| Overhang audit | `inspect.overhang.report` | `{"body": "Name", "direction": [0,0,1], "angle": 45}` (`direction` = build-up vector) |
| Parametric stability sweep | `inspect.parameter_sweep` | `{"parameter": "W", "from": 220, "to": 248, "steps": 4}` (**`from`/`to` must be numbers, not strings**) |
| Save `.sc` design | `file.save` | `{"path": "...", "overwrite": true}` |
| Export `.step` / `.3mf` | `file.export` | `{"path": "...", "format": "3mf"\|"step", "bodies": [...], "quality": "fine", "lay_on_print_faces": true}` |

## WSL → Windows Export Path Bridge

When running `solidcraft-cli.exe` from WSL, SolidCraft rejects `\\wsl.localhost\...` UNC paths.

1. Stage saves and exports in a local Windows folder, e.g. `C:\Users\<win_user>\AppData\Local\Temp\solidcraft-exports\`.
2. Pass `allow_paths=[r"C:\Users\<win_user>\AppData\Local\Temp\solidcraft-exports"]` to `call_mcp` (adds `--allow-path`).
3. Copy exported files from `/mnt/c/Users/<win_user>/AppData/Local/Temp/solidcraft-exports/` into `/home/<user>/<project>/exports/`.
