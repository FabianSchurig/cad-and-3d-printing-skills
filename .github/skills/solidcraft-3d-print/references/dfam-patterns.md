# Support-Free 3D-Print DfAM Patterns

Battle-tested mechanical rules for FDM printers (e.g., Bambu Lab P2S, `0.4 mm` nozzle, `0.20 mm` layers, PLA / PETG / PETG-CF).

## Tolerance & Wall Rules

| Fit Type | Radial / Side Clearance | Notes |
|---|---|---|
| Press / retention snap nub | `0.00` to `-0.10 mm` interference (or `0.25–0.30 mm` barb deflection) | Paired with cantilever flex relief |
| Sliding dovetail / clip-on hook | `0.20–0.25 mm` per mating face | Verified with `inspect.clearance` |
| Drop-in tray / flush socket cover | `0.25 mm` per side | Clean hairline seam, effortless insertion |
| Minimum printable wall / rim | **`≥ 0.90 mm`** (`≥ 2` perimeters on `0.4 mm` nozzle) | Prefer `1.2–2.0 mm` for load-bearing walls |

## Support-Free Overhang & Bridge Geometry

- **Safe planar ramp angle (`41°–43°` + vertical exit step):** Design angled ramps at `41°–43°` rather than `45°` nominal. Whenever a sloped cut extends past a body boundary for clean boolean subtraction, add a **vertical exit step** outside the body so cut-through margin keeps every face `≤ 43°`.
- **Self-supporting pass-through cutouts (pointed `43°` roof):** Give vertical walls' pass-through slots and horizontal tray sockets a `43°` pointed triangular apex along the build direction so the top closes with zero horizontal bridging.
- **Break-away bridge support fins:** When a functional underside rail or channel requires a bridge `> 30 mm` along the print axis, place thin **`0.80 mm`** (2-perimeter) sacrificial vertical fins every `20–25 mm` inside the channel mouth:
  - Anchor the bottom of each fin to the lower wall with a small `~2.0 × 0.8 mm` snap-off tab.
  - Leave an exact **`0.20 mm` (1-layer) air gap** between the fin top and the bridged upper surface, plus `≥ 1.0 mm` gap from the channel back wall so the fins snap out cleanly with pliers.

## Cantilever Snap-Fit Clips & Blanking Plugs

- **Standardized socket geometry:** Reuse one identical throat + undercut + flange-seat cross-section across every mounting site so all clip sizes and blanking plugs are 100% interchangeable:
  - Flush flange seat: `+2.0 mm` per side wider than throat, depth `≥ 0.90 mm` below the lowest visible surface (ensures blanking plugs have a 2-perimeter rim!).
  - Throat wall: `1.4 mm` thick along insertion axis.
  - Catch undercut behind throat: expands `±0.70 mm` wider than throat via a **`41.2°` support-free catch ramp**.
- **Cantilever snap arms on the insert:**
  - Add twin side barbs (`±0.55 mm` past boss, `±0.30 mm` past throat wall, `42.5°` catch slope so they print support-free).
  - Cut twin `1.3–1.4 mm` flex-relief slots inboard of the barbs to form **`1.1–1.2 mm` thick, `2.5–3.1 mm` long cantilever arms** (keeps PETG bending strain around `6–8%` for a crisp, repeatable click).
  - Orient print face so XY perimeter loops run along the bending plane where possible, or upside-down on the flat top flange (`0°` overhangs).
- **Surface-matched blanking plugs:** Continue adjacent flutes/ribs at exact pitch and elevation across the plug face; add a `42°–43°` bottom bevel if printed upright so rib starts print support-free.

## Boolean & Manifold Hygiene

- **Overlap boolean joins by `≥ 0.10 mm`** into the parent solid so faces merge cleanly into a single manifold solid.
- **Keep cutouts `≥ 0.50 mm` clear of tangential edges/vertices** (or cut cleanly `≥ 0.50 mm` past them) to preserve clean manifold edges during 3MF tessellation.
- **Check physical paths end-to-end:** For cables (USB-C typical Ø `3.0 / 3.6 / 4.2 / 5.0 mm`), align every clip bore along the actual cable travel axis and verify diagonal clearance (`≥ 1.5×` cable Ø) at every bend or backplate transition.
