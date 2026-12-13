# Multi-View Concept Reference Generation

When starting a new 3D-printable product from an idea (rather than existing photos or a physical part), lock aesthetics, proportions, and part splits visually **before** writing CAD geometry.

## Sequence

1. **Hero 3/4 Concept Image:** Generate 1–2 studio product renders showing the overall form, functional zones (trays, hooks, ports, vents), and two-tone or multi-color filament color blocking.
2. **Orthographic Multi-View Turnaround:** Once the user picks a hero direction, generate aligned orthographic views on a clean neutral background:
   - **Front view** (face-on symmetry, vertical/horizontal alignment, pattern pitch)
   - **Side profile** (overhang angles, wall taper, depth proportions, mount clearance)
   - **Top view** (tray depth, wall thickness, corner radii, accessory sockets)
   - **Rear / Bottom view** (keyhole mounts, cable chase, underside rails, bed contact face)
3. **Design-for-Printability Review:** Before translating the concept views into the Step 1 build plan, verify every visual detail against FDM constraints:
   - Replace floating curves or steep downward overhangs with `≤ 43°` ramps, chamfers, or separate snap-fit/drop-in parts.
   - Align color transitions along **separate printable bodies** (avoids AMS purge waste and unlocks cleaner print orientations).
   - Confirm where real-world mated objects (phones, cables, bottles, screws, tools) sit in every view.

## Prompt Ingredients for Clean CAD Reference Images

- Specify exact camera angle (`orthographic front elevation`, `orthographic right side profile`, `orthographic top-down view`, `rear three-quarter view`).
- Name matte/satin 3D-printed filament textures and exact color contrast so part boundaries are unmistakable.
- Request plain light-gray studio backdrop, even diffused lighting, and zero distracting props in orthographic views (keep props like phones or keys in a separate usage hero shot).
- Inspect every generated view directly before drafting the Step 1 plan; regenerate any view whose geometry contradicts the hero shot.
