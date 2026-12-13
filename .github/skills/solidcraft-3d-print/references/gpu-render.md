# SolidCraft GPU Studio Product Render Reference

Execute these steps in strict order — SolidCraft refuses studio presets, physical backdrops, and area lights until a raytrace method is active.

## 1. Apply Filament PBR Appearances

Assign realistic filament looks with `appearance.assign` before opening Render mode:

- **Satin PETG / PLA** (e.g., Bambu PETG HF Cream `33401`): `color: "#f9dfb9"`, `roughness: 0.36`, `metallic: 0.0`, `dielectric_ior: 1.56`
- **Matte Carbon-Fiber PETG-CF** (e.g., Bambu PETG-CF Violet Purple `31700`): `color: "#583061"`, `roughness: 0.58`, `metallic: 0.05`, `dielectric_ior: 1.56`

## 2. Configure Raytracer First, Then Stage & Lights

1. Activate GPU path tracing via `render.settings.set` **first**:
   - `job.method = "gpu_path"`
   - `tone_map = "aces_fitted"` *(valid variants: `"aces_fitted"` or `"reinhard"`)*
   - `width = 1920`, `height = 1440`, `samples = 192`, denoiser enabled.
2. Hide any parked spare/alternate bodies via `browser.visibility` so only the assembled hero product appears.
3. Configure stage and lighting (look up exact params via `find_commands {"query": "render.", "detail": true}` if needed):
   - Apply a clean cyclorama studio backdrop (`render.stage.backdrop`).
   - Set neutral studio HDRI (`~0.55` intensity) + sculpted dual area softboxes (`5400 K` high front-left key + `6300 K` front-right rim) via `render.lights.add`.
   - Frame a `35°` product lens hero angle (`yaw = -2.48, pitch = 0.34` for `+Y`-facing models) via `view.apply`.
4. Save the render setup inside the design (`render.setup.save`, e.g. `"ProductHero"`).

## 3. Render & Wait for Completion

- Start the GPU render job and poll render status until the job reports completed **before** calling `render.image.save` (saving while in progress throws `NotCompleted`).
- Save via the Windows temp staging path (`--allow-path`), copy the PNG into `exports/` (and artifact dir if embedding in a walkthrough), visually inspect with `read_file`, then restore visibility of parked bodies before saving `.sc`.
