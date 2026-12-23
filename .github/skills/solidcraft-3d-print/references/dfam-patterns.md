# Support-Free 3D-Print DfAM Patterns

Unified FFF/FDM mechanical design rules for `0.4 mm` nozzles (`≈ 0.45 mm` extrusion width) and `0.20 mm` layers (PLA / PETG HF / PETG-CF). Calibrate critical fits on a quick test coupon (`print-failure-diagnosis`) when tolerances are tight.

## Feature, Wall & Clearance Rules

| Feature | Starting Value | Notes |
|---|---|---|
| Minimum printable wall / rim | `≥ 0.90 mm` (`≥ 2` perimeters) | Use `1.2–2.0 mm` for structural walls |
| Minimum pin / post Ø | `≥ 1.8 mm` (`4` perimeters) | Prefer bought metal pins for high-load shafts |
| Minimum vertical hole Ø | `≥ 2.0 mm` | Undersize and ream/drill for press bearings |
| Clearance — press / tight lock (no glue) | `0.05–0.075 mm` per side | Calibrated Bambu P2S: `0.05 mm` PETG HF (ductile), `0.075 mm` PLA (rigid) |
| Clearance — snug / snap-fit socket | `0.10–0.12 mm` per side | Zero-rattle hand-removable snap fits (`0.10 mm` PLA, `0.12 mm` PETG HF) |
| Clearance — sliding dovetail / rail | `0.15–0.20 mm` per side | `0.15 mm` PLA, `0.18–0.20 mm` PETG HF (higher friction); verify with `inspect.clearance` |
| Clearance — drop-in tray / free-moving | `0.15–0.25 mm` per side | `0.15 mm` hairline drop-in; `0.25 mm` for print-in-place hinges/free-spinning |
| Fastener holes (tap / self-tap / heat-set) | `90%` / `96%` / `98%` of major Ø | Modelled threads `≥ M5`, vertical axis only; use Bambu Studio *XY Hole / Auto-Circle Compensation* for tight bores |
| Hex nut trap | Across-flats `+ 0.40 mm` | Bridges cleanly on bed side; 1–2 layer sacrificial skin over open bore |
| Raised emboss / text | `≥ 0.90 mm` wide, `≤ 0.90 mm` proud | Confirm every glyph contour survives CAD extrude |
| Engraved recess | `≥ 0.50 mm` wide | |
| Bed-contact base edge | `0.30 mm` chamfer | Prevents elephant's-foot interference (no brim) |
| Large-part base corners | `R ≥ 4.0 mm` | Reduces PETG/PLA corner warping |
| Downward-facing edges | Chamfer (`≤ 43°`), not fillet | Bottom fillets start near `90°` and droop |

*(Clearances tuned for calibrated Bambu Lab CoreXY printers — P2S / P1S / X1C, `0.4 mm` nozzle, `0.20 mm` layers: PLA shrinks `~0.3–0.4%`, PETG HF `~0.4–0.6%`. Generic FFF baseline adapted from Hydra Research, [Design Rules for FFF 3D Printing](https://www.hydraresearch3d.com/design-rules).)*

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
- **Split cantilever snap-tenon clearance & strain rule:** When a split tenon has two opposing arms flexing inward into a central relief slot, the center slot width MUST be **`≥ 2 × δ_per_arm + 0.5 mm`** (e.g., `2.4 mm` slot for `0.55 mm/arm` barb catch — a narrow `1.2 mm` slot bottoms out before the barbs clear!). Verify elastic bending strain `ε = 1.5·h·δ / L² ≤ 1.5–2.0%` and always print flexing clips/latches in compliant **PETG HF** (never PETG-CF or PLA Matte).
- **Hidden internal locking groove & G1 tangent curves (hole-free 2-part clips):** Instead of visible top-through snap slots, cut a `39°–42°` chamfered internal groove (`solid.revolve`) inside a rigid outer collar plus a flat rear D-key anti-rotation seat; a compliant PETG HF spring insert snaps in from the front with zero visible holes, zero overhangs, and full `-Z / +Z / +Y / rotation` lock. Build collar-to-frame ears and flared S-curve clip tips with analytical tangent `sketch.arc.three_point` blends rather than polygon kinks + tiny fillets.
- **Seamless front-panel snap detents:** When a decorative accent panel should show zero front cutouts, add `42°–43°` XY-ramped lateral detent nubs (`+0.35–0.40 mm` per side) printed flat on the bed — zero overhangs, clean tilt-in snap retention.
- **Surface-matched blanking plugs:** Continue adjacent flutes/ribs at exact pitch and elevation across the plug face; add a `42°–43°` bottom bevel when printed upright so rib starts print support-free.
- **Dust/debris seals:** Use an overlap or labyrinth (`≥ 2×` clearance overlap) rather than a straight butt gap; slope interior container shelves to `≥ 45°`.

## Modular Wall Mounts, Pegboards & Fastener Counterbores

- **Gravity-locking concealed dovetail mount:** Taper the vertical dovetail **narrow at the TOP, wide at the BOTTOM** (`42°` flanks, `0.18 mm` sliding clearance for PETG HF, `41°` top roof) so the heavy holder drops over the narrow top and wedges tighter under gravity. Keep the rear of the adapter plate and the main body coplanar (`Y = 0.0 mm`) for flush wall contact with zero rocking, and add a bottom cantilever `AntiLiftLatch` in PETG HF.
- **Built-in pen-marking access for concealed wall mounts:** When a removable front accent panel (e.g., fluted backplate) covers the main frame's rear spine, cut self-supporting (`42°` pointed-roof) windows straight through the hidden spine aligned to the concealed wall-mount screw centers. Users can hold the assembled frame + mount on the wall, mark every screw hole directly with a pen, and hide the cutouts behind the accent panel — eliminating throwaway drill templates and saving filament.
- **Flat-bottom counterbores over `90°` countersinks in thin plates:** In mounting plates `≤ 7 mm` thick, a `90°` conical countersink thins the remaining wall (`~2.7 mm`) and induces hoop splitting when tightened. Prefer a flat-bottom counterbore (e.g., `Ø 10.6 × 2.4 mm` leaving `≥ 3.8 mm` solid wall, zero overhangs) and specify max compatible screw head height (`≤ 2.2 mm` pan/wafer/truss head).
- **IKEA SKÅDIS hook kinematics (`5.0 × 15.0 mm` pill slot, `R = 2.5 mm`, `5.0 mm` board, `40 × 40 mm` pitch, `20 mm` stagger):** Because the slot ends are semicircles, the effective straight insertion height at `4.6 mm` hook width is **`11.96 mm`** (NOT `15.0 mm`!). Keep total hook height **`≤ 10.6 mm`** (`4.2 mm` neck + `6.4 mm` drop). Add an anti-lift `LockPeg` (`≥ 0.75 mm` top margin + `45°` nose bevels for painted `4.8 mm` slots) trapped behind the main body.
- **Euro / Einhell pegboard hook kinematics (`9.8 × 9.8 mm` square hole, `38.0 × 38.0 mm` pitch, `~1.5 mm` steel):** Keep hook width `9.0 mm` and total height `≤ 8.4 mm` (`+0.8 mm` X / `+1.4 mm` Z insertion clearance). Add a flat-printed U-bar anti-lift peg engaging the open upper half of the top holes, trapped behind the main body.
- **XY-grain orientation for load-bearing lock pegs:** Never print small anti-lift pegs upright with a sharp `90°` step across Z layers (weak interlayer shear, especially in PETG-CF). Design them as side-printed T-profiles or flat-printed U-bars so continuous XY perimeters carry `100%` of the shear load.

## Boolean, Manifold & Material Hygiene

- **Overlap boolean joins by `≥ 0.10 mm`** into the parent solid so faces merge cleanly into a single manifold solid.
- **Keep cutouts `≥ 0.50 mm` clear of tangential edges/vertices** (or cut cleanly `≥ 0.50 mm` past them) to preserve clean manifold edges during 3MF tessellation.
- **Trace physical envelopes end-to-end:** For cables (USB-C typical Ø `3.0 / 3.6 / 4.2 / 5.0 mm`), align every clip bore along the actual cable travel axis and verify diagonal clearance (`≥ 1.5×` cable Ø) at every bend or panel transition.
- **Heat & safety:** Use PETG HF / PETG-CF / ASA for warm environments (PLA softens in cars/sunlight); note that PETG creeps under sustained heat + load. For non-certified accessories near safety-relevant parts (child-seat anchors, restraints, tie-downs), explicitly state no load rating and zero safety interference.
