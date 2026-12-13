# Support-Free 3D-Print DfAM Patterns

Unified FFF/FDM mechanical design rules for `0.4 mm` nozzles (`≈ 0.45 mm` extrusion width) and `0.20 mm` layers (PLA / PETG HF / PETG-CF). Calibrate critical fits on a quick test coupon (`print-failure-diagnosis`) when tolerances are tight.

## Feature, Wall & Clearance Rules

| Feature | Starting Value | Notes |
|---|---|---|
| Minimum printable wall / rim | `≥ 0.90 mm` (`≥ 2` perimeters) | Use `1.2–2.0 mm` for structural walls |
| Minimum pin / post Ø | `≥ 1.8 mm` (`4` perimeters) | Prefer bought metal pins for high-load shafts |
| Minimum vertical hole Ø | `≥ 2.0 mm` | Undersize and ream/drill for press bearings |
| Clearance — tight / press retention | `0.00` to `0.10 mm` per side | Or `0.25–0.30 mm` barb deflection with flex slots |
| Clearance — sliding dovetail / hook | `0.20–0.25 mm` per mating face | Verify with `inspect.clearance` |
| Clearance — drop-in tray / flush plug | `0.25 mm` per side | Clean hairline seam, smooth drop-in |
| Fastener holes (tap / self-tap / heat-set) | `90%` / `96%` / `98%` of major Ø | Modelled threads `≥ M5`, vertical axis only |
| Hex nut trap | Across-flats `+ 0.40 mm` | Bridges cleanly on bed side; 1–2 layer sacrificial skin over open bore |
| Raised emboss / text | `≥ 0.90 mm` wide, `≤ 0.90 mm` proud | Confirm every glyph contour survives CAD extrude |
| Engraved recess | `≥ 0.50 mm` wide | |
| Bed-contact base edge | `0.30 mm` chamfer | Prevents elephant's-foot interference (no brim) |
| Large-part base corners | `R ≥ 4.0 mm` | Reduces PETG/PLA corner warping |
| Downward-facing edges | Chamfer (`≤ 43°`), not fillet | Bottom fillets start near `90°` and droop |

*(Baseline FFF rules adapted from Hydra Research, [Design Rules for FFF 3D Printing](https://www.hydraresearch3d.com/design-rules).)*

## Support-Free Overhang & Bridge Geometry

- **Safe planar ramp angle (`41°–43°` + vertical exit step):** Design angled ramps at `41°–43°` rather than `45°` nominal. Whenever a sloped cut extends past a body boundary for clean boolean subtraction, add a **vertical exit step** outside the body so cut-through margin keeps every face `≤ 43°`.
- **Self-supporting cutouts (pointed `43°` roof / teardrop):** Give vertical walls' pass-through slots and horizontal tray sockets a `43°` pointed triangular apex along the build direction, and give horizontal round holes a small teardrop peak or 1-layer flat top so they close without droop.
- **Short unsupported bridges:** Keep unsupported flat spans `≤ 10 mm` (or `≤ 25 mm` when bridged straight across straight walls). For holes over unsupported bridges, stack two bridging rectangles (`1×` and `2×` layer height).
- **Break-away bridge support fins:** When a functional underside rail or channel requires a bridge `> 30 mm` along the print axis, place thin **`0.80 mm`** (2-perimeter) sacrificial vertical fins every `20–25 mm` inside the channel mouth:
  - Anchor the bottom of each fin to the lower wall with a `~2.0 × 0.8 mm` snap-off tab.
  - Leave an exact **`0.20 mm` (1-layer) air gap** between the fin top and the bridged upper surface, plus `≥ 1.0 mm` gap from the channel back wall so the fins snap out cleanly with pliers.

## Closures, Cantilever Snap-Fits & Surface-Matched Blanking Plugs

- **Positive locks over friction plugs:** Any lid, cover, or hook under load, airflow, or vibration needs a positive lock (dovetail rail, bayonet, or barbed cantilever detent). Orient snap arms so bending runs **along the XY layer lines** (not across Z layers) and keep arms slender to stay within PETG's elastic strain (`~6–8%`).
- **Standardized interchangeable sockets:** Reuse one identical throat + undercut + flange-seat cross-section across every mounting site so sized clips and blanking plugs swap freely:
  - Flush flange seat: `+2.0 mm` per side wider than throat, depth **`≥ 0.90 mm`** below the lowest visible surface (gives blanking plugs a solid 2-perimeter rim).
  - Throat wall: `1.4 mm` thick along the insertion axis.
  - Catch undercut behind throat: expands `±0.70 mm` wider than throat via a **`41.2°` support-free catch ramp**.
- **Cantilever snap insert:** Pair twin side barbs (`±0.55 mm` past boss, `±0.30 mm` past throat wall, `42.5°` catch slope) with twin `1.3–1.4 mm` inboard flex-relief slots creating `1.1–1.2 mm` thick, `2.5–3.1 mm` long cantilever arms.
- **Surface-matched blanking plugs:** Continue adjacent flutes/ribs at exact pitch and elevation across the plug face; add a `42°–43°` bottom bevel when printed upright so rib starts print support-free.
- **Dust/debris seals:** Use an overlap or labyrinth (`≥ 2×` clearance overlap) rather than a straight butt gap; slope interior container shelves to `≥ 45°`.

## Boolean, Manifold & Material Hygiene

- **Overlap boolean joins by `≥ 0.10 mm`** into the parent solid so faces merge cleanly into a single manifold solid.
- **Keep cutouts `≥ 0.50 mm` clear of tangential edges/vertices** (or cut cleanly `≥ 0.50 mm` past them) to preserve clean manifold edges during 3MF tessellation.
- **Trace physical envelopes end-to-end:** For cables (USB-C typical Ø `3.0 / 3.6 / 4.2 / 5.0 mm`), align every clip bore along the actual cable travel axis and verify diagonal clearance (`≥ 1.5×` cable Ø) at every bend or panel transition.
- **Heat & safety:** Use PETG HF / PETG-CF / ASA for warm environments (PLA softens in cars/sunlight); note that PETG creeps under sustained heat + load. For non-certified accessories near safety-relevant parts (child-seat anchors, restraints, tie-downs), explicitly state no load rating and zero safety interference.
